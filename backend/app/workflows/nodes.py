from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.db.models import ReplyDraft, Review
from app.services.llm_service import LLMService
from app.services.rag_service import RAGService
from app.services.reply_validator import ReplyValidator
from app.services.review_classifier import ReviewClassifier
from app.workflows.review_reply_state import ReviewReplyState


def load_review(state: ReviewReplyState) -> ReviewReplyState:
    db: Session = state["db"]
    review = db.get(Review, state["review_id"])
    if review is None:
        raise NotFoundError(f"Review {state['review_id']} was not found.")
    return {"review": review}


def classify_review(state: ReviewReplyState) -> ReviewReplyState:
    review: Review = state["review"]
    classification = ReviewClassifier().classify(review.rating, review.text)
    return {"classification": classification}


def retrieve_product_context(state: ReviewReplyState) -> ReviewReplyState:
    db: Session = state["db"]
    review: Review = state["review"]
    contexts = RAGService().retrieve_context(db, review.product_id, review.text)
    return {"product_context": contexts}


def generate_reply_draft(state: ReviewReplyState) -> ReviewReplyState:
    review: Review = state["review"]
    review_payload = {
        "id": review.id,
        "wb_feedback_id": review.wb_feedback_id,
        "rating": review.rating,
        "text": review.text,
        "classification": state["classification"],
    }
    draft = LLMService().generate_reply_draft(review_payload, state.get("product_context", []))
    return {"draft": draft}


def validate_reply(state: ReviewReplyState) -> ReviewReplyState:
    review: Review = state["review"]
    draft = ReplyValidator().validate(
        state["draft"],
        review.text,
        has_question="?" in (review.text or ""),
    )
    return {"draft": draft}


def save_reply_draft(state: ReviewReplyState) -> ReviewReplyState:
    db: Session = state["db"]
    review: Review = state["review"]
    draft = state["draft"]
    db_draft = ReplyDraft(
        review_id=review.id,
        answer_text=draft.answer_text,
        confidence=draft.confidence,
        risk_level=draft.risk_level,
        needs_human_approval=draft.needs_human_approval,
        used_sources_json=draft.used_sources,
        validation_issues_json=draft.validation_issues,
        status="draft",
    )
    review.status = "draft_generated"
    db.add(db_draft)
    db.commit()
    db.refresh(db_draft)
    return {"saved_draft_id": db_draft.id}
