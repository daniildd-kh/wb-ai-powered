from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.product import ProductRead


class ReviewRead(BaseModel):
    id: int
    wb_feedback_id: str
    product_id: int
    rating: int
    text: str | None = None
    status: str
    raw_payload_json: dict
    created_at: datetime
    product: ProductRead | None = None

    model_config = ConfigDict(from_attributes=True)
