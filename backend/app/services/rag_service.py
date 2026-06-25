import math

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import DocumentChunk
from app.schemas.document import RetrievedContext
from app.services.embeddings_service import EmbeddingsService


class RAGService:
    def __init__(self, embeddings_service: EmbeddingsService | None = None) -> None:
        self.embeddings_service = embeddings_service or EmbeddingsService()

    def retrieve_context(
        self,
        db: Session,
        product_id: int,
        review_text: str | None,
        top_k: int = 3,
    ) -> list[RetrievedContext]:
        query = (review_text or "").strip()
        if not query:
            return []

        query_embedding = self.embeddings_service.embed_text(query)
        chunks = db.scalars(
            select(DocumentChunk).where(DocumentChunk.product_id == product_id)
        ).all()

        ranked: list[RetrievedContext] = []
        for chunk in chunks:
            if not chunk.embedding:
                continue
            # TODO: Replace in-memory cosine scoring with pgvector operator search:
            # ORDER BY document_chunks.embedding <=> :query_embedding LIMIT :top_k
            score = self._cosine_similarity(query_embedding, list(chunk.embedding))
            ranked.append(
                RetrievedContext(
                    source_name=chunk.source_name,
                    chunk_text=chunk.chunk_text,
                    score=round(score, 4),
                )
            )

        return sorted(ranked, key=lambda item: item.score, reverse=True)[:top_k]

    def _cosine_similarity(self, left: list[float], right: list[float]) -> float:
        dot = sum(a * b for a, b in zip(left, right))
        left_norm = math.sqrt(sum(a * a for a in left))
        right_norm = math.sqrt(sum(b * b for b in right))
        if not left_norm or not right_norm:
            return 0.0
        return dot / (left_norm * right_norm)
