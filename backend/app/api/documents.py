from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.document import DocumentIngestResult
from app.services.document_ingestion_service import DocumentIngestionService

router = APIRouter()


@router.post("/ingest", response_model=DocumentIngestResult)
def ingest_documents(db: Session = Depends(get_db)) -> DocumentIngestResult:
    return DocumentIngestionService().ingest_product_docs(db)
