from abc import ABC, abstractmethod

from app.core.config import get_settings
from app.schemas.document import RetrievedContext
from app.schemas.draft import ReplyDraftData


class LLMProvider(ABC):
    @abstractmethod
    def generate_reply_draft(
        self,
        review: dict,
        product_context: list[RetrievedContext],
    ) -> ReplyDraftData:
        raise NotImplementedError


class MockLLMProvider(LLMProvider):
    def generate_reply_draft(
        self,
        review: dict,
        product_context: list[RetrievedContext],
    ) -> ReplyDraftData:
        text = (review.get("text") or "").strip()
        rating = int(review.get("rating") or 0)
        sources = [context.source_name for context in product_context]
        risk_level = "high" if review.get("classification") == "high_risk" else "low"

        if "?" in text and product_context:
            answer_text = (
                "Здравствуйте! Спасибо за вопрос. По информации из документации товара: "
                f"{product_context[0].chunk_text[:220].strip()}"
            )
            confidence = "medium"
        elif rating >= 4:
            answer_text = "Здравствуйте! Спасибо за отзыв и высокую оценку. Рады, что товар вам понравился."
            confidence = "high"
        elif risk_level == "high":
            answer_text = (
                "Здравствуйте! Спасибо, что сообщили о проблеме. Нам жаль, что вы столкнулись "
                "с такой ситуацией. Передадим обращение специалисту для проверки и аккуратного ответа."
            )
            confidence = "low"
        else:
            answer_text = (
                "Здравствуйте! Спасибо за обратную связь. Нам важно разобраться в ситуации, "
                "поэтому передадим отзыв специалисту."
            )
            confidence = "medium"

        return ReplyDraftData(
            answer_text=answer_text,
            confidence=confidence,
            risk_level=risk_level,
            needs_human_approval=risk_level == "high",
            used_sources=sources,
            validation_issues=[],
        )


class GigaChatLLMProvider(LLMProvider):
    def __init__(self, api_key: str | None) -> None:
        self.api_key = api_key

    def generate_reply_draft(
        self,
        review: dict,
        product_context: list[RetrievedContext],
    ) -> ReplyDraftData:
        # TODO: Connect GigaChat SDK/API and keep the output constrained to ReplyDraftData.
        raise NotImplementedError("GigaChat provider is a skeleton.")


class OpenAILLMProvider(LLMProvider):
    def __init__(self, api_key: str | None) -> None:
        self.api_key = api_key

    def generate_reply_draft(
        self,
        review: dict,
        product_context: list[RetrievedContext],
    ) -> ReplyDraftData:
        # TODO: Connect OpenAI Responses API and parse structured output into ReplyDraftData.
        raise NotImplementedError("OpenAI provider is a skeleton.")


class LLMService:
    def __init__(self, provider: LLMProvider | None = None) -> None:
        settings = get_settings()
        if provider:
            self.provider = provider
        elif settings.llm_provider == "gigachat":
            self.provider = GigaChatLLMProvider(settings.llm_api_key)
        elif settings.llm_provider == "openai":
            self.provider = OpenAILLMProvider(settings.llm_api_key)
        else:
            self.provider = MockLLMProvider()

    def generate_reply_draft(
        self,
        review: dict,
        product_context: list[RetrievedContext],
    ) -> ReplyDraftData:
        return self.provider.generate_reply_draft(review, product_context)
