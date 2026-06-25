from pydantic import BaseModel

from app.schemas.document import RetrievedContext
from app.schemas.draft import ReplyDraftData


class ReviewWorkflowResult(BaseModel):
    review_id: int
    classification: str
    contexts: list[RetrievedContext]
    draft: ReplyDraftData
