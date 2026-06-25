from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.db.models import ReplyDraft
from app.workflows.review_reply_graph import build_review_reply_graph


class DraftService:
    def generate_for_review(self, db: Session, review_id: int) -> ReplyDraft:
        graph = build_review_reply_graph()
        state = graph.invoke({"db": db, "review_id": review_id})
        draft = db.get(ReplyDraft, state["saved_draft_id"])
        if draft is None:
            raise NotFoundError("Reply draft was not saved.")
        return draft

    def list_drafts(self, db: Session) -> list[ReplyDraft]:
        return list(db.scalars(select(ReplyDraft).order_by(ReplyDraft.created_at.desc())).all())

    def get_draft(self, db: Session, draft_id: int) -> ReplyDraft:
        draft = db.get(ReplyDraft, draft_id)
        if draft is None:
            raise NotFoundError(f"Draft {draft_id} was not found.")
        return draft
