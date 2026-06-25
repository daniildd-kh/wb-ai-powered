from typing import Any

import httpx

from app.integrations.wb.base import WBClient


class RealWBClient(WBClient):
    def __init__(self, api_token: str, base_url: str = "https://feedbacks-api.wildberries.ru") -> None:
        self.api_token = api_token
        self.base_url = base_url

    def _headers(self) -> dict[str, str]:
        return {"Authorization": self.api_token}

    async def get_unanswered_feedbacks(self) -> list[dict[str, Any]]:
        # TODO: Map the real WB feedback endpoint response to the internal review shape.
        async with httpx.AsyncClient(base_url=self.base_url, headers=self._headers()) as client:
            response = await client.get("/api/v1/feedbacks", params={"isAnswered": "false"})
            response.raise_for_status()
            return response.json().get("data", {}).get("feedbacks", [])

    async def get_feedback_by_id(self, feedback_id: str) -> dict[str, Any] | None:
        # TODO: Confirm the exact WB endpoint and normalize nullable responses/errors.
        async with httpx.AsyncClient(base_url=self.base_url, headers=self._headers()) as client:
            response = await client.get(f"/api/v1/feedback/{feedback_id}")
            response.raise_for_status()
            return response.json().get("data")

    async def send_feedback_answer(self, feedback_id: str, answer_text: str) -> dict[str, Any]:
        # TODO: Add retries, rate limits, audit log, and explicit human approval gate.
        async with httpx.AsyncClient(base_url=self.base_url, headers=self._headers()) as client:
            response = await client.patch(
                "/api/v1/feedbacks",
                json={"id": feedback_id, "text": answer_text},
            )
            response.raise_for_status()
            return response.json()
