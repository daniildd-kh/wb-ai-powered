import hashlib
from abc import ABC, abstractmethod

from app.core.config import get_settings


class EmbeddingsProvider(ABC):
    @abstractmethod
    def embed_text(self, text: str) -> list[float]:
        raise NotImplementedError


class MockEmbeddingsProvider(EmbeddingsProvider):
    dimension = 8

    def embed_text(self, text: str) -> list[float]:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        values = [digest[i] / 255 for i in range(self.dimension)]
        total = sum(values) or 1
        return [round(value / total, 6) for value in values]


class RealEmbeddingsProvider(EmbeddingsProvider):
    def __init__(self, api_key: str | None) -> None:
        self.api_key = api_key

    def embed_text(self, text: str) -> list[float]:
        # TODO: Connect OpenAI/GigaChat or an internal embeddings provider.
        raise NotImplementedError("Real embeddings provider is not implemented in the skeleton.")


class EmbeddingsService:
    def __init__(self, provider: EmbeddingsProvider | None = None) -> None:
        settings = get_settings()
        if provider:
            self.provider = provider
        elif settings.embeddings_provider == "mock":
            self.provider = MockEmbeddingsProvider()
        else:
            self.provider = RealEmbeddingsProvider(settings.llm_api_key)

    def embed_text(self, text: str) -> list[float]:
        return self.provider.embed_text(text)
