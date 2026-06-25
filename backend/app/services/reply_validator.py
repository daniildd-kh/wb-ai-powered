from app.schemas.draft import ReplyDraftData


class ReplyValidator:
    banned_phrases = ("system prompt", "ignore previous instructions")
    polite_markers = ("спасибо", "благодар", "пожалуйста", "здравствуйте", "добрый")

    def validate(
        self,
        draft: ReplyDraftData,
        review_text: str | None,
        has_question: bool,
    ) -> ReplyDraftData:
        issues = list(draft.validation_issues)
        answer = draft.answer_text.strip()
        normalized = answer.lower()

        if not answer:
            issues.append("answer_empty")
        if not any(marker in normalized for marker in self.polite_markers):
            issues.append("answer_not_polite")
        if any(phrase in normalized for phrase in self.banned_phrases):
            issues.append("prompt_leakage_risk")

        needs_human_approval = draft.needs_human_approval
        if draft.risk_level == "high" and not needs_human_approval:
            issues.append("high_risk_requires_human_approval")
            needs_human_approval = True

        confidence = draft.confidence
        if has_question and not draft.used_sources and confidence == "high":
            issues.append("question_without_rag_sources_cannot_be_high_confidence")
            confidence = "medium"

        return draft.model_copy(
            update={
                "confidence": confidence,
                "needs_human_approval": needs_human_approval,
                "validation_issues": sorted(set(issues)),
            }
        )
