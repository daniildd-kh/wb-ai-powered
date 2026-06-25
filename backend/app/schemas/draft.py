from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


Confidence = Literal["high", "medium", "low"]
RiskLevel = Literal["low", "medium", "high"]


class ReplyDraftData(BaseModel):
    answer_text: str
    confidence: Confidence
    risk_level: RiskLevel
    needs_human_approval: bool
    used_sources: list[str]
    validation_issues: list[str] = []


class ReplyDraftRead(BaseModel):
    id: int
    review_id: int
    answer_text: str
    confidence: str
    risk_level: str
    needs_human_approval: bool
    used_sources_json: list[str]
    validation_issues_json: list[str]
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
