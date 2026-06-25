from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.db.models import ReplyDraft
from app.db.session import get_db
from app.schemas.draft import ReplyDraftRead
from app.services.draft_service import DraftService

router = APIRouter()


@router.get("", response_model=list[ReplyDraftRead])
def list_drafts(db: Session = Depends(get_db)) -> list[ReplyDraft]:
    return DraftService().list_drafts(db)


@router.get("/{draft_id}", response_model=ReplyDraftRead)
def get_draft(draft_id: int, db: Session = Depends(get_db)) -> ReplyDraft:
    try:
        return DraftService().get_draft(db, draft_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
