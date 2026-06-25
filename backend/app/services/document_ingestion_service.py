from pathlib import Path

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.db.models import DocumentChunk, Product
from app.schemas.document import DocumentIngestResult
from app.services.embeddings_service import EmbeddingsService


class DocumentIngestionService:
    def __init__(self, embeddings_service: EmbeddingsService | None = None) -> None:
        self.embeddings_service = embeddings_service or EmbeddingsService()

    def ingest_product_docs(
        self,
        db: Session,
        product_id: int = 1,
        docs_dir: Path | None = None,
        chunk_size: int = 700,
    ) -> DocumentIngestResult:
        docs_path = docs_dir or Path(__file__).resolve().parents[1] / "data" / "product_docs"
        product = db.get(Product, product_id)
        if product is None:
            product = db.scalar(select(Product).where(Product.wb_nm_id == 100100))
        if product is None:
            product = Product(
                wb_nm_id=100100,
                name="Термокружка Steel Cup 500",
                description="Sample product used by the mock demo flow.",
            )
            db.add(product)
            db.flush()

        db.execute(delete(DocumentChunk).where(DocumentChunk.product_id == product.id))

        ingested = 0
        sources: list[str] = []
        for file_path in sorted(docs_path.glob("*.md")):
            text = file_path.read_text(encoding="utf-8")
            sources.append(file_path.name)
            for index, chunk_text in enumerate(self._chunk_text(text, chunk_size)):
                db.add(
                    DocumentChunk(
                        product_id=product.id,
                        source_name=file_path.name,
                        chunk_text=chunk_text,
                        embedding=self.embeddings_service.embed_text(chunk_text),
                        metadata_json={"chunk_index": index},
                    )
                )
                ingested += 1

        db.commit()
        return DocumentIngestResult(product_id=product.id, ingested_chunks=ingested, sources=sources)

    def _chunk_text(self, text: str, chunk_size: int) -> list[str]:
        paragraphs = [part.strip() for part in text.split("\n\n") if part.strip()]
        chunks: list[str] = []
        current = ""

        for paragraph in paragraphs:
            if len(current) + len(paragraph) + 2 <= chunk_size:
                current = f"{current}\n\n{paragraph}".strip()
            else:
                if current:
                    chunks.append(current)
                current = paragraph

        if current:
            chunks.append(current)
        return chunks
