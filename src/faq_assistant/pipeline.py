"""4-Stage RAG Workflow Pipeline: Input/Triage -> Retrieve & Synthesize -> Verify -> Output/Escalate."""

import os
from pathlib import Path
import re
from typing import List, Optional, Set

from faq_assistant.gap_logger import KnowledgeGapLogger
from faq_assistant.kb_loader import chunk_articles, load_articles
from faq_assistant.llm_client import LLMClient, create_llm_client, load_env_file
from faq_assistant.models import (
    ArticleStatus,
    AssistantOutcome,
    ClaimCheck,
    DraftResponse,
    FinalAssistantReply,
    QueryIntent,
    RetrievedChunk,
    VerificationReport,
)
from faq_assistant.prompts import FALLBACK_TEMPLATES
from faq_assistant.retriever import HybridRetriever, tokenize


class FAQPipeline:
    """Orchestrates the end-to-end grounded FAQ workflow for Case Study #149."""

    def __init__(
        self,
        kb_dir: Path,
        gap_log_path: Path,
        llm_client: Optional[LLMClient] = None,
        top_k: Optional[int] = None,
        min_similarity: Optional[float] = None,
    ) -> None:
        env_path = kb_dir.parent / ".env"
        load_env_file(env_path if env_path.exists() else None)

        self.kb_dir = kb_dir
        self.articles = load_articles(kb_dir)
        self.chunks = chunk_articles(self.articles)
        self.retriever = HybridRetriever(self.chunks)
        self.llm = llm_client or create_llm_client(env_path=env_path if env_path.exists() else None)
        self.gap_logger = KnowledgeGapLogger(gap_log_path)
        self.top_k = top_k if top_k is not None else int(os.getenv("RAG_TOP_K", "4"))
        self.min_similarity = (
            min_similarity
            if min_similarity is not None
            else float(os.getenv("RAG_MIN_SIMILARITY", "0.14"))
        )

    def verify_draft(
        self,
        draft: DraftResponse,
        retrieved: List[RetrievedChunk],
    ) -> VerificationReport:
        """Stage 3 Verification Gate: audit citations and verify each claim against passages."""
        retrieved_map = {r.chunk.article_id: r.chunk for r in retrieved}
        failure_reasons: List[str] = []

        # 1. Verify every cited article_id and URL genuinely exists in retrieved chunks
        citation_integrity_ok = True
        for cite in draft.citations:
            matched_chunk = retrieved_map.get(cite.article_id)
            if not matched_chunk or matched_chunk.article_url != cite.url:
                citation_integrity_ok = False
                failure_reasons.append(
                    f"Citation mismatch or hallucinated source: {cite.article_id}"
                )

        if not draft.evidence_sufficient:
            return VerificationReport(
                passed=False,
                claim_checks=[],
                citation_integrity_ok=citation_integrity_ok,
                grounding_score=0.0,
                failure_reasons=failure_reasons or ["Draft reported insufficient evidence."],
            )

        if not draft.citations:
            failure_reasons.append("Missing required source citations.")
            return VerificationReport(
                passed=False,
                claim_checks=[],
                citation_integrity_ok=False,
                grounding_score=0.0,
                failure_reasons=failure_reasons,
            )

        # 2. Verify every factual claim sentence against combined text of cited passages
        cited_ids = {c.article_id for c in draft.citations}
        cited_corpus = " ".join(
            r.chunk.text for r in retrieved if r.chunk.article_id in cited_ids
        ).replace("**", "")
        cited_tokens: Set[str] = set(tokenize(cited_corpus))
        cited_numbers: Set[str] = set(re.findall(r"\b\d+(?:\.\d+)?\b", cited_corpus))

        # Strip inline citation tags like [KB-001] or [KB-001#C02] and Markdown bolding before auditing
        clean_answer = re.sub(r"\[KB-\d+(?:#C\d+)?\]", "", draft.answer_text)
        clean_answer = clean_answer.replace("**", "").strip()
        raw_claims = [
            s.strip()
            for s in re.split(r"(?<=[.!?])\s+", clean_answer)
            if len(s.strip()) > 8
        ]

        claim_checks: List[ClaimCheck] = []
        supported_count = 0
        for claim in raw_claims:
            c_tokens = set(tokenize(claim))
            c_numbers = set(re.findall(r"\b\d+(?:\.\d+)?\b", claim))

            token_overlap = len(c_tokens & cited_tokens) / max(1, len(c_tokens))
            numbers_ok = c_numbers.issubset(cited_numbers)
            # Benign short lead-in sentences with zero numbers need lower lexical threshold;
            # substantive factual claims require >=45% lexical grounding + 100% exact numeric match.
            is_supported = numbers_ok and (
                token_overlap >= 0.45 or (len(c_tokens) <= 4 and token_overlap >= 0.25)
            )

            if is_supported:
                supported_count += 1
            else:
                failure_reasons.append(
                    f"Claim failed strict grounding check (overlap={token_overlap:.2f}, numbers_ok={numbers_ok}): {claim}"
                )

            claim_checks.append(
                ClaimCheck(
                    claim_text=claim,
                    supported=is_supported,
                    supporting_article_id=draft.citations[0].article_id if is_supported else None,
                    confidence="High" if is_supported else "Low",
                )
            )

        total_claims = max(1, len(claim_checks))
        grounding_score = round(supported_count / total_claims, 4)
        passed = citation_integrity_ok and grounding_score == 1.0

        return VerificationReport(
            passed=passed,
            claim_checks=claim_checks,
            citation_integrity_ok=citation_integrity_ok,
            grounding_score=grounding_score,
            failure_reasons=failure_reasons,
        )

    def answer_question(self, question: str, log_gaps: bool = True) -> FinalAssistantReply:
        """Execute the full 4-stage workflow for a single user question."""
        # STAGE 1: Input & Triage
        triage = self.llm.triage(question)

        if triage.intent == QueryIntent.ADVERSARIAL_OR_INJECTION:
            outcome = AssistantOutcome.ESCALATED_MISLEADING
            reason = triage.escalation_reason or "Adversarial or prompt-injection attempt."
            if log_gaps:
                self.gap_logger.log_gap(question, outcome, reason, [])
            return FinalAssistantReply(
                question=question,
                outcome=outcome,
                answer=FALLBACK_TEMPLATES["misleading_adversarial"],
                citations=[],
                escalated=True,
                escalation_queue="Trust & Safety Review",
                escalation_reason=reason,
                confidence_score=0.0,
                triage=triage,
                retrieved_chunks=[],
                verification=VerificationReport(
                    passed=False,
                    failure_reasons=[reason],
                    grounding_score=0.0,
                ),
                logged_as_kb_gap=log_gaps,
            )

        if triage.intent == QueryIntent.ACCOUNT_SPECIFIC:
            outcome = AssistantOutcome.ESCALATED_ACCOUNT_SPECIFIC
            reason = triage.escalation_reason or "Requires private workspace/account lookup."
            if log_gaps:
                self.gap_logger.log_gap(question, outcome, reason, [])
            return FinalAssistantReply(
                question=question,
                outcome=outcome,
                answer=FALLBACK_TEMPLATES["account_specific"],
                citations=[],
                escalated=True,
                escalation_queue="Authenticated Support Tier-2",
                escalation_reason=reason,
                confidence_score=0.0,
                triage=triage,
                retrieved_chunks=[],
                verification=VerificationReport(
                    passed=False,
                    failure_reasons=[reason],
                    grounding_score=0.0,
                ),
                logged_as_kb_gap=log_gaps,
            )

        # STAGE 2: AI Processing (Hybrid Retrieval + Grounded Synthesis)
        retrieved = self.retriever.search(triage.normalized_query, top_k=self.top_k)
        top_score = retrieved[0].combined_confidence if retrieved else 0.0
        draft = self.llm.synthesize(
            question=question,
            retrieved=retrieved,
            min_similarity=self.min_similarity,
        )

        # STAGE 3: Validation Gate (Outdated / Conflict / Grounding Check)
        # Only escalate as outdated if an outdated chunk actually exists in retrieved passages
        # AND either the top chunk itself is outdated or no approved chunk sufficiently answers.
        outdated_chunks = [
            r.chunk for r in retrieved if r.chunk.article_status == ArticleStatus.OUTDATED
        ]
        top_is_outdated = bool(
            retrieved and retrieved[0].chunk.article_status == ArticleStatus.OUTDATED
        )
        if draft.detected_outdated and outdated_chunks and (
            top_is_outdated or not draft.evidence_sufficient
        ):
            top = outdated_chunks[0]
            outcome = AssistantOutcome.ESCALATED_OUTDATED
            reason = f"Matched deprecated article {top.article_id} ({top.deprecated_date})."
            msg = FALLBACK_TEMPLATES["outdated_source"].format(
                article_id=top.article_id,
                title=top.article_title,
                deprecated_date=top.deprecated_date or "earlier release",
                superseded_by=top.superseded_by or "latest help docs",
            )
            if log_gaps:
                self.gap_logger.log_gap(question, outcome, reason, retrieved)
            return FinalAssistantReply(
                question=question,
                outcome=outcome,
                answer=msg,
                citations=draft.citations,
                escalated=True,
                escalation_queue="Migration & Docs Maintenance",
                escalation_reason=reason,
                confidence_score=top_score,
                triage=triage,
                retrieved_chunks=retrieved,
                verification=VerificationReport(
                    passed=False,
                    failure_reasons=[reason],
                    grounding_score=0.0,
                ),
                logged_as_kb_gap=log_gaps,
            )

        if draft.detected_conflict:
            outcome = AssistantOutcome.ESCALATED_CONFLICTING
            articles_summary = "; ".join(
                f"{c.article_id} ({c.title})" for c in draft.citations
            )
            reason = f"Conflicting policy passages detected across: {articles_summary}"
            msg = FALLBACK_TEMPLATES["conflicting_sources"].format(
                articles_summary=articles_summary
            )
            if log_gaps:
                self.gap_logger.log_gap(question, outcome, reason, retrieved)
            return FinalAssistantReply(
                question=question,
                outcome=outcome,
                answer=msg,
                citations=draft.citations,
                escalated=True,
                escalation_queue="Policy & Billing Operations",
                escalation_reason=reason,
                confidence_score=top_score,
                triage=triage,
                retrieved_chunks=retrieved,
                verification=VerificationReport(
                    passed=False,
                    failure_reasons=[reason],
                    grounding_score=0.0,
                ),
                logged_as_kb_gap=log_gaps,
            )

        verification = self.verify_draft(draft, retrieved)

        if not draft.evidence_sufficient or not verification.passed:
            outcome = AssistantOutcome.ESCALATED_LOW_CONFIDENCE
            reason = (
                "; ".join(verification.failure_reasons)
                if verification.failure_reasons
                else "Insufficient grounded evidence in approved knowledge base."
            )
            if log_gaps:
                self.gap_logger.log_gap(question, outcome, reason, retrieved)
            return FinalAssistantReply(
                question=question,
                outcome=outcome,
                answer=FALLBACK_TEMPLATES["low_confidence"],
                citations=[],
                escalated=True,
                escalation_queue="Support Engineering & KB Editors",
                escalation_reason=reason,
                confidence_score=top_score,
                triage=triage,
                retrieved_chunks=retrieved,
                verification=verification,
                logged_as_kb_gap=log_gaps,
            )

        # STAGE 4: Verified Output with deduplicated Inline Citations
        unique_citations = []
        seen_cite_keys = set()
        for cite in draft.citations:
            key = (cite.article_id, cite.section)
            if key not in seen_cite_keys:
                seen_cite_keys.add(key)
                unique_citations.append(cite)

        return FinalAssistantReply(
            question=question,
            outcome=AssistantOutcome.ANSWERED,
            answer=draft.answer_text,
            citations=unique_citations,
            escalated=False,
            confidence_score=top_score,
            triage=triage,
            retrieved_chunks=retrieved,
            verification=verification,
            logged_as_kb_gap=False,
        )
