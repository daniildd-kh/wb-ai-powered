from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentIngestResult(BaseModel):
    product_id: int
    ingested_chunks: int
    sources: list[str]


class DocumentChunkRead(BaseModel):
    id: int
    product_id: int
    source_name: str
    chunk_text: str
    metadata_json: dict
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RetrievedContext(BaseModel):
    source_name: str
    chunk_text: str
    score: float
