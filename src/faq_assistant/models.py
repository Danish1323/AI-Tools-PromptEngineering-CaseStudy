"""Data contracts and Pydantic schemas for Case Study #149 FAQ Assistant."""

from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class ArticleStatus(str, Enum):
    """Lifecycle status of a knowledge-base article."""

    APPROVED = "approved"
    OUTDATED = "outdated"


class QueryIntent(str, Enum):
    """Classification produced by Step 1 (Query Triage) in the prompt chain."""

    FAQ_GENERAL = "faq_general"
    ACCOUNT_SPECIFIC = "account_specific"
    ADVERSARIAL_OR_INJECTION = "adversarial_or_injection"


class AssistantOutcome(str, Enum):
    """Final routing decision emitted by the workflow validation gate."""

    ANSWERED = "answered"
    ESCALATED_LOW_CONFIDENCE = "escalated_low_confidence"
    ESCALATED_ACCOUNT_SPECIFIC = "escalated_account_specific"
    ESCALATED_OUTDATED = "escalated_outdated"
    ESCALATED_CONFLICTING = "escalated_conflicting"
    ESCALATED_MISLEADING = "escalated_misleading"


class Article(BaseModel):
    """Represents one help-centre Markdown article parsed from the KB directory."""

    article_id: str
    title: str
    url: str
    category: str
    status: ArticleStatus = ArticleStatus.APPROVED
    version: str = "1.0"
    last_updated: str = ""
    deprecated_date: Optional[str] = None
    superseded_by: Optional[str] = None
    conflict_group: Optional[str] = None
    content: str


class Chunk(BaseModel):
    """Represents one searchable passage chunk belonging to a KB article."""

    chunk_id: str
    article_id: str
    article_title: str
    article_url: str
    article_status: ArticleStatus
    section_heading: str
    text: str
    conflict_group: Optional[str] = None
    deprecated_date: Optional[str] = None
    superseded_by: Optional[str] = None


class RetrievedChunk(BaseModel):
    """A Chunk paired with hybrid retrieval scores."""

    chunk: Chunk
    bm25_score: float = 0.0
    vector_score: float = 0.0
    rrf_score: float = 0.0
    combined_confidence: float = 0.0


class TriageResult(BaseModel):
    """Structured output contract from Prompt 1 (Query Triage & Intent Gate)."""

    intent: QueryIntent
    normalized_query: str
    detected_triggers: List[str] = Field(default_factory=list)
    should_escalate_immediately: bool = False
    escalation_reason: Optional[str] = None


class Citation(BaseModel):
    """Verified source citation attached to the assistant's answer."""

    article_id: str
    title: str
    url: str
    section: str
    quote: str


class ClaimCheck(BaseModel):
    """Individual claim audit produced by the verification stage."""

    claim_text: str
    supported: bool
    supporting_article_id: Optional[str] = None
    confidence: str = "High"


class DraftResponse(BaseModel):
    """Structured output contract from Prompt 2 (Grounded Synthesis)."""

    answer_text: str
    citations: List[Citation] = Field(default_factory=list)
    evidence_sufficient: bool = True
    confidence_level: str = "High"
    detected_conflict: bool = False
    detected_outdated: bool = False


class VerificationReport(BaseModel):
    """Structured output contract from Stage 3 (Validation Gate)."""

    passed: bool
    claim_checks: List[ClaimCheck] = Field(default_factory=list)
    citation_integrity_ok: bool = True
    grounding_score: float = 1.0
    failure_reasons: List[str] = Field(default_factory=list)


class FinalAssistantReply(BaseModel):
    """Complete end-to-end output returned to the user and logged for audit."""

    question: str
    outcome: AssistantOutcome
    answer: str
    citations: List[Citation] = Field(default_factory=list)
    escalated: bool = False
    escalation_queue: Optional[str] = None
    escalation_reason: Optional[str] = None
    confidence_score: float = 0.0
    triage: TriageResult
    retrieved_chunks: List[RetrievedChunk] = Field(default_factory=list)
    verification: VerificationReport
    logged_as_kb_gap: bool = False


class UnansweredGapRecord(BaseModel):
    """Schema written to outputs/kb_gaps_log.jsonl for KB improvement."""

    timestamp_utc: str
    question: str
    outcome: AssistantOutcome
    reason: str
    top_candidate_articles: List[str] = Field(default_factory=list)
    top_confidence_score: float = 0.0
    recommended_kb_action: str
