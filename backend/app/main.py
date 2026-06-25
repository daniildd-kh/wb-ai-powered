from fastapi import FastAPI
from sqlalchemy import text

from app.api import documents, drafts, health, reviews
from app.core.logging import configure_logging
from app.db.models import Base
from app.db.session import engine

configure_logging()

app = FastAPI(
    title="WB Review RAG Assistant Skeleton",
    version="0.1.0",
    description="Architecture skeleton for AI-assisted Wildberries review replies.",
)


@app.on_event("startup")
def on_startup() -> None:
    with engine.begin() as connection:
        connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.create_all(bind=engine)


app.include_router(health.router)
app.include_router(documents.router, prefix="/api/documents", tags=["documents"])
app.include_router(reviews.router, prefix="/api/reviews", tags=["reviews"])
app.include_router(drafts.router, prefix="/api/drafts", tags=["drafts"])
