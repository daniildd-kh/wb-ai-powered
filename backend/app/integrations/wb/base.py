from abc import ABC, abstractmethod
from typing import Any


class WBClient(ABC):
    @abstractmethod
    async def get_unanswered_feedbacks(self) -> list[dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    async def get_feedback_by_id(self, feedback_id: str) -> dict[str, Any] | None:
        raise NotImplementedError

    @abstractmethod
    async def send_feedback_answer(self, feedback_id: str, answer_text: str) -> dict[str, Any]:
        raise NotImplementedError
