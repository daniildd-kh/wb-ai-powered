HIGH_RISK_WORDS = ("брак", "сломался", "опасно", "возврат")


class ReviewClassifier:
    def classify(self, rating: int, text: str | None) -> str:
        normalized_text = (text or "").strip().lower()

        if any(word in normalized_text for word in HIGH_RISK_WORDS):
            return "high_risk"
        if "?" in normalized_text:
            return "question"
        if rating <= 3:
            return "complaint"
        if rating >= 4 and not normalized_text:
            return "positive_empty"
        if rating >= 4 and normalized_text:
            return "positive_with_text"
        return "unclear"
