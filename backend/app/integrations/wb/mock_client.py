from typing import Any

from app.integrations.wb.base import WBClient


class MockWBClient(WBClient):
    def __init__(self) -> None:
        self._feedbacks = [
            {
                "id": "mock-feedback-1",
                "wb_nm_id": 100100,
                "product_name": "Термокружка Steel Cup 500",
                "product_description": "Термокружка из нержавеющей стали, объем 500 мл.",
                "rating": 5,
                "text": "Отличная кружка, тепло держит долго!",
            },
            {
                "id": "mock-feedback-2",
                "wb_nm_id": 100100,
                "product_name": "Термокружка Steel Cup 500",
                "product_description": "Термокружка из нержавеющей стали, объем 500 мл.",
                "rating": 4,
                "text": "Можно ли мыть крышку в посудомойке?",
            },
            {
                "id": "mock-feedback-3",
                "wb_nm_id": 100100,
                "product_name": "Термокружка Steel Cup 500",
                "product_description": "Термокружка из нержавеющей стали, объем 500 мл.",
                "rating": 2,
                "text": "Крышка сломалась через неделю, хочу возврат.",
            },
        ]

    async def get_unanswered_feedbacks(self) -> list[dict[str, Any]]:
        return self._feedbacks

    async def get_feedback_by_id(self, feedback_id: str) -> dict[str, Any] | None:
        return next((item for item in self._feedbacks if item["id"] == feedback_id), None)

    async def send_feedback_answer(self, feedback_id: str, answer_text: str) -> dict[str, Any]:
        return {"feedback_id": feedback_id, "answer_text": answer_text, "status": "mock_sent"}
