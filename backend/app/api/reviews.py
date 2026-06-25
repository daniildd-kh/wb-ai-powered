from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.db.models import Product, Review
from app.db.session import get_db
from app.integrations.wb.mock_client import MockWBClient
from app.schemas.draft import ReplyDraftRead
from app.schemas.review import ReviewRead
from app.services.draft_service import DraftService

router = APIRouter()


@router.post("/sync", response_model=list[ReviewRead])
async def sync_reviews(db: Session = Depends(get_db)) -> list[Review]:
    # Mock mode is intentional for the skeleton. RealWBClient can be wired here
    # after token handling, retries, rate limits, and response mapping are done.
    client = MockWBClient()
    feedbacks = await client.get_unanswered_feedbacks()
    synced_reviews: list[Review] = []

    for feedback in feedbacks:
        product = db.scalar(select(Product).where(Product.wb_nm_id == feedback["wb_nm_id"]))
        if product is None:
            product = Product(
                wb_nm_id=feedback["wb_nm_id"],
                name=feedback["product_name"],
                description=feedback.get("product_description"),
            )
            db.add(product)
            db.flush()

        review = db.scalar(
            select(Review).where(Review.wb_feedback_id == feedback["id"])
        )
        if review is None:
            review = Review(
                wb_feedback_id=feedback["id"],
                product_id=product.id,
                rating=feedback["rating"],
                text=feedback.get("text"),
                status="new",
                raw_payload_json=feedback,
            )
            db.add(review)
        else:
            review.rating = feedback["rating"]
            review.text = feedback.get("text")
            review.raw_payload_json = feedback
        synced_reviews.append(review)

    db.commit()
    for review in synced_reviews:
        db.refresh(review)
    return synced_reviews


@router.get("", response_model=list[ReviewRead])
def list_reviews(db: Session = Depends(get_db)) -> list[Review]:
    return list(db.scalars(select(Review).order_by(Review.created_at.desc())).all())


@router.get("/{review_id}", response_model=ReviewRead)
def get_review(review_id: int, db: Session = Depends(get_db)) -> Review:
    review = db.get(Review, review_id)
    if review is None:
        raise HTTPException(status_code=404, detail="Review not found")
    return review


@router.post("/{review_id}/generate-draft", response_model=ReplyDraftRead)
def generate_draft(review_id: int, db: Session = Depends(get_db)):
    try:
        return DraftService().generate_for_review(db, review_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
