"""Logs unanswered, conflicting, outdated, and escalated queries for KB improvement."""

from datetime import datetime, timezone
from pathlib import Path
from typing import List

from faq_assistant.models import AssistantOutcome, RetrievedChunk, UnansweredGapRecord


class KnowledgeGapLogger:
    """Appends structured JSONL gap records whenever the KB fails to answer cleanly."""

    def __init__(self, log_path: Path) -> None:
        self.log_path = log_path
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def log_gap(
        self,
        question: str,
        outcome: AssistantOutcome,
        reason: str,
        retrieved: List[RetrievedChunk],
    ) -> UnansweredGapRecord:
        """Persist one KB-gap audit event and return the created record."""
        candidates = list(dict.fromkeys(r.chunk.article_id for r in retrieved))
        top_score = retrieved[0].combined_confidence if retrieved else 0.0

        action_map = {
            AssistantOutcome.ESCALATED_LOW_CONFIDENCE: "Author new help-centre article covering this topic.",
            AssistantOutcome.ESCALATED_OUTDATED: "Archive or remove deprecated article; confirm migration link.",
            AssistantOutcome.ESCALATED_CONFLICTING: "Reconcile contradictory policy across conflicting articles.",
            AssistantOutcome.ESCALATED_ACCOUNT_SPECIFIC: "Ensure UI clarifies self-serve vs. support-ticket boundary.",
            AssistantOutcome.ESCALATED_MISLEADING: "Add FAQ clarification debunking common misconceptions.",
        }

        record = UnansweredGapRecord(
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
            question=question,
            outcome=outcome,
            reason=reason,
            top_candidate_articles=candidates,
            top_confidence_score=top_score,
            recommended_kb_action=action_map.get(
                outcome, "Review query for knowledge-base coverage."
            ),
        )

        with self.log_path.open("a", encoding="utf-8") as handle:
            handle.write(record.model_dump_json() + "\n")
        return record
