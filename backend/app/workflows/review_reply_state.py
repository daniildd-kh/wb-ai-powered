from typing import Any, TypedDict

from app.schemas.document import RetrievedContext
from app.schemas.draft import ReplyDraftData


class ReviewReplyState(TypedDict, total=False):
    db: Any
    review_id: int
    review: Any
    classification: str
    product_context: list[RetrievedContext]
    draft: ReplyDraftData
    saved_draft_id: int
