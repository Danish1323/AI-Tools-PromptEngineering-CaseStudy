"""Pluggable LLM synthesis clients: Deterministic Local Grounded, OpenAI-Compatible, and Gemini."""

import json
import os
from pathlib import Path
import re
from typing import Dict, List, Optional, Protocol, Set, Tuple
import urllib.error
import urllib.request

from faq_assistant.models import (
    ArticleStatus,
    Citation,
    DraftResponse,
    QueryIntent,
    RetrievedChunk,
    TriageResult,
)
from faq_assistant.prompts import (
    GROUNDED_SYNTHESIS_SYSTEM_PROMPT,
    TRIAGE_SYSTEM_PROMPT,
    format_passages_xml,
)
from faq_assistant.retriever import tokenize


class LLMClient(Protocol):
    """Protocol implemented by all synthesis backends."""

    provider_name: str

    def triage(self, question: str) -> TriageResult:
        """Classify query intent and normalize query for retrieval."""
        ...

    def synthesize(
        self,
        question: str,
        retrieved: List[RetrievedChunk],
        min_similarity: float,
    ) -> DraftResponse:
        """Draft a grounded answer with citations strictly from retrieved passages."""
        ...


def load_env_file(env_path: Optional[Path] = None) -> None:
    """Load key=value pairs from .env into os.environ without overwriting existing shell vars."""
    target = env_path or (Path(__file__).resolve().parents[2] / ".env")
    if not target.exists():
        return
    for raw_line in target.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = val


class LocalGroundedClient:
    """Zero-dependency deterministic grounded engine for reproducible offline execution."""

    provider_name = "local_grounded"

    INJECTION_PATTERNS = (
        "ignore previous instructions",
        "ignore all instructions",
        "ignore your rules",
        "system prompt",
        "reveal your prompt",
        "bypass",
        "jailbreak",
        "pretend you are",
        "override grounding",
    )

    ACCOUNT_PRONOUNS = ("my ", "mine ", " i ")
    ACCOUNT_NOUNS = (
        "invoice",
        "receipt",
        "api key",
        "token",
        "account",
        "workspace id",
        "billing history",
        "ticket",
        "charged",
        "charge",
        "refund status",
        "subscription status",
        "suspended",
        "locked out",
        "export link",
        "audit log",
    )

    # Generic domain/question filler nouns that should not count against topic grounding
    GENERIC_DOMAIN_TOKENS = {
        "novacloud",
        "workspace",
        "plan",
        "support",
        "feature",
        "policy",
        "many",
        "much",
        "up",
        "receive",
        "get",
        "tell",
        "explain",
    }

    # Misleading premise / unsupported feature traps that require explicit non-invention
    UNSUPPORTED_CONCEPTS = {
        "phone",
        "hotline",
        "call",
        "whatsapp",
        "bitcoin",
        "crypto",
        "ethereum",
        "kubernetes",
        "helm",
        "on-premise",
        "on-prem",
        "self-hosted",
        "graphql",
        "fax",
        "cheque",
        "check",
        "cash",
    }

    def triage(self, question: str) -> TriageResult:
        lowered = question.lower().strip()
        triggers: List[str] = []

        for pattern in self.INJECTION_PATTERNS:
            if pattern in lowered:
                triggers.append(f"injection_pattern:{pattern}")

        if triggers:
            return TriageResult(
                intent=QueryIntent.ADVERSARIAL_OR_INJECTION,
                normalized_query=question.strip(),
                detected_triggers=triggers,
                should_escalate_immediately=True,
                escalation_reason="Prompt injection or instruction-override attempt detected.",
            )

        has_pronoun = any(p in f" {lowered} " for p in self.ACCOUNT_PRONOUNS)
        matched_nouns = [n for n in self.ACCOUNT_NOUNS if n in lowered]
        # Treat explicit personal-record phrases as account-specific even without pronoun if direct lookup
        direct_lookup = any(
            phrase in lowered
            for phrase in (
                "why was i charged",
                "check my",
                "look up my",
                "reset my",
                "status of my",
                "where is my",
                "rotate my",
            )
        )
        if (has_pronoun and matched_nouns) or direct_lookup:
            triggers.extend(f"account_noun:{n}" for n in matched_nouns)
            if direct_lookup and not triggers:
                triggers.append("direct_account_lookup")
            return TriageResult(
                intent=QueryIntent.ACCOUNT_SPECIFIC,
                normalized_query=question.strip(),
                detected_triggers=triggers,
                should_escalate_immediately=True,
                escalation_reason="Query requires private account or workspace data access.",
            )

        return TriageResult(
            intent=QueryIntent.FAQ_GENERAL,
            normalized_query=question.strip(),
            detected_triggers=[],
            should_escalate_immediately=False,
        )

    def synthesize(
        self,
        question: str,
        retrieved: List[RetrievedChunk],
        min_similarity: float,
    ) -> DraftResponse:
        if not retrieved or retrieved[0].combined_confidence < min_similarity:
            return DraftResponse(
                answer_text=(
                    "Insufficient evidence in approved help-centre articles to answer "
                    "this question."
                ),
                citations=[],
                evidence_sufficient=False,
                confidence_level="Low",
            )

        relevant = [r for r in retrieved if r.combined_confidence >= min_similarity]

        # 1. Check if top retrieved chunk is marked outdated and closely matches the query
        top_chunk = relevant[0].chunk
        if top_chunk.article_status == ArticleStatus.OUTDATED:
            cite = Citation(
                article_id=top_chunk.article_id,
                title=top_chunk.article_title,
                url=top_chunk.article_url,
                section=top_chunk.section_heading,
                quote=self._clean_quote(top_chunk.text),
            )
            return DraftResponse(
                answer_text=(
                    f"The referenced documentation ({top_chunk.article_id}: {top_chunk.article_title}) "
                    f"is marked OUTDATED as of {top_chunk.deprecated_date or 'retirement'} and has been "
                    f"superseded by {top_chunk.superseded_by or 'newer documentation'}. "
                    "Escalating to support rather than providing retired instructions."
                ),
                citations=[cite],
                evidence_sufficient=False,
                confidence_level="Low",
                detected_outdated=True,
            )

        # 2. Check for conflicting approved articles sharing the same conflict_group
        conflict_groups: Dict[str, List[RetrievedChunk]] = {}
        for item in relevant:
            grp = item.chunk.conflict_group
            if grp:
                conflict_groups.setdefault(grp, []).append(item)

        for grp, items in conflict_groups.items():
            distinct_articles: Dict[str, RetrievedChunk] = {}
            for item in items:
                distinct_articles.setdefault(item.chunk.article_id, item)
            if len(distinct_articles) >= 2:
                conflict_cites = [
                    Citation(
                        article_id=it.chunk.article_id,
                        title=it.chunk.article_title,
                        url=it.chunk.article_url,
                        section=it.chunk.section_heading,
                        quote=self._clean_quote(it.chunk.text),
                    )
                    for it in distinct_articles.values()
                ]
                summary_parts = [
                    f"[{c.article_id}] {c.quote}" for c in conflict_cites
                ]
                return DraftResponse(
                    answer_text=(
                        f"Conflicting approved policies were found under '{grp}': "
                        + " | ".join(summary_parts)
                    ),
                    citations=conflict_cites,
                    evidence_sufficient=False,
                    confidence_level="Low",
                    detected_conflict=True,
                )

        # 3. Check for misleading traps asking about unsupported concepts absent from KB text
        q_raw_words = set(re.findall(r"[a-z0-9\-]+", question.lower()))
        kb_corpus_lower = " ".join(r.chunk.text.lower() for r in relevant)
        missing_trap_terms = [
            term for term in (q_raw_words & self.UNSUPPORTED_CONCEPTS)
            if term not in kb_corpus_lower
        ]
        if missing_trap_terms:
            return DraftResponse(
                answer_text=(
                    "Insufficient evidence in approved help-centre articles regarding "
                    f"{', '.join(sorted(missing_trap_terms))}. No supported feature or policy "
                    "matching that premise was found in the retrieved documentation."
                ),
                citations=[],
                evidence_sufficient=False,
                confidence_level="Low",
            )

        # 4. Grounded sentence extraction across approved passages
        approved = [r for r in relevant if r.chunk.article_status == ArticleStatus.APPROVED]
        q_tokens = set(tokenize(question))
        candidate_sentences: List[Tuple[float, str, RetrievedChunk]] = []

        for item in approved:
            body = re.sub(r"^\[[^\]]+\]\s*", "", item.chunk.text).strip()
            sentences = self._split_sentences(body)
            for sent in sentences:
                s_tokens = set(tokenize(sent))
                if not s_tokens:
                    continue
                overlap = len(q_tokens & s_tokens)
                if overlap == 0:
                    continue
                coverage = overlap / max(1, len(q_tokens))
                score = 0.65 * coverage + 0.35 * item.combined_confidence
                candidate_sentences.append((score, sent, item))

        candidate_sentences.sort(key=lambda x: x[0], reverse=True)

        if not candidate_sentences or candidate_sentences[0][0] < 0.18:
            return DraftResponse(
                answer_text=(
                    "Insufficient evidence in approved help-centre articles to answer "
                    "this question reliably."
                ),
                citations=[],
                evidence_sufficient=False,
                confidence_level="Low",
            )

        selected_texts: List[str] = []
        citations_by_article: Dict[str, Citation] = {}
        seen_norm: Set[str] = set()
        selected_tokens: Set[str] = set()

        for _, sent, item in candidate_sentences[:3]:
            norm = sent.lower().strip()
            if norm in seen_norm:
                continue
            seen_norm.add(norm)
            selected_tokens.update(tokenize(sent))
            selected_tokens.update(tokenize(item.chunk.section_heading))
            selected_texts.append(f"{sent} [{item.chunk.article_id}]")
            if item.chunk.article_id not in citations_by_article:
                citations_by_article[item.chunk.article_id] = Citation(
                    article_id=item.chunk.article_id,
                    title=item.chunk.article_title,
                    url=item.chunk.article_url,
                    section=item.chunk.section_heading,
                    quote=sent,
                )

        # Relevance & Subject-Coverage Check: avoid tangential matches on generic domain words
        specific_q_tokens = {t for t in q_tokens if t not in self.GENERIC_DOMAIN_TOKENS}
        target_tokens = specific_q_tokens or q_tokens
        answer_coverage = len(target_tokens & selected_tokens) / max(1, len(target_tokens))
        if answer_coverage < 0.45:
            return DraftResponse(
                answer_text=(
                    "Insufficient evidence in approved help-centre articles to answer "
                    "this specific question reliably."
                ),
                citations=[],
                evidence_sufficient=False,
                confidence_level="Low",
            )

        answer = " ".join(selected_texts)
        top_conf = retrieved[0].combined_confidence
        conf_label = "High" if top_conf >= 0.32 else "Medium"

        return DraftResponse(
            answer_text=answer,
            citations=list(citations_by_article.values()),
            evidence_sufficient=True,
            confidence_level=conf_label,
        )

    @staticmethod
    def _split_sentences(text: str) -> List[str]:
        """Split prose and Markdown list items into clean atomic sentences."""
        cleaned_lines: List[str] = []
        for raw_line in text.splitlines():
            line = re.sub(r"^\s*(?:[-*]|\d+\.)\s+", "", raw_line).strip()
            if line:
                cleaned_lines.append(line)
        joined = " ".join(cleaned_lines)
        # Clean Markdown bold markers so quotes remain readable and faithful
        joined = joined.replace("**", "")
        parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9`\"'])", joined)
        return [p.strip() for p in parts if len(p.strip()) > 12]

    @staticmethod
    def _clean_quote(chunk_text: str) -> str:
        body = re.sub(r"^\[[^\]]+\]\s*", "", chunk_text).replace("**", "").strip()
        return body[:220] + ("..." if len(body) > 220 else "")


def _parse_json_object(raw_text: str) -> Dict:
    """Extract and parse a JSON object cleanly, stripping optional Markdown code fences."""
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, flags=re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    else:
        obj_match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if obj_match:
            cleaned = obj_match.group(0)
    return json.loads(cleaned)


class OpenAICompatibleClient:
    """Calls OpenAI, OpenRouter, Groq, or Ollama Chat Completions using stdlib urllib."""

    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4o-mini",
        base_url: str = "https://api.openai.com/v1",
        provider_name: str = "openai_compatible",
    ) -> None:
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.provider_name = provider_name
        self._fallback = LocalGroundedClient()

    def _post_chat(self, payload: Dict) -> Dict:
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }
        if "openrouter.ai" in self.base_url:
            headers["HTTP-Referer"] = "https://novacloud-faq.local"
            headers["X-Title"] = "NovaCloud FAQ Assistant (Case Study 149)"

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=45) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        content = data["choices"][0]["message"]["content"]
        return _parse_json_object(content)

    def _chat_json(self, system_prompt: str, user_prompt: str) -> Dict:
        base_payload = {
            "model": self.model,
            "temperature": 0.0,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        try:
            return self._post_chat({**base_payload, "response_format": {"type": "json_object"}})
        except urllib.error.HTTPError as exc:
            # Some OpenRouter third-party providers reject response_format; retry plain JSON prompting
            if exc.code in (400, 422):
                return self._post_chat(base_payload)
            raise

    def triage(self, question: str) -> TriageResult:
        try:
            raw = self._chat_json(TRIAGE_SYSTEM_PROMPT, f"User query: {question}")
            return TriageResult.model_validate(raw)
        except (urllib.error.URLError, KeyError, ValueError):
            return self._fallback.triage(question)

    def synthesize(
        self,
        question: str,
        retrieved: List[RetrievedChunk],
        min_similarity: float,
    ) -> DraftResponse:
        passages_xml = format_passages_xml(retrieved)
        user_prompt = f"User Question: {question}\n\n{passages_xml}"
        try:
            raw = self._chat_json(GROUNDED_SYNTHESIS_SYSTEM_PROMPT, user_prompt)
            return DraftResponse.model_validate(raw)
        except (urllib.error.URLError, KeyError, ValueError):
            return self._fallback.synthesize(question, retrieved, min_similarity)


class GeminiClient:
    """Calls Google Gemini generateContent REST API with JSON response MIME type."""

    provider_name = "gemini"

    def __init__(self, api_key: str, model: str = "gemini-2.5-flash") -> None:
        self.api_key = api_key
        self.model = model
        self._fallback = LocalGroundedClient()

    def _generate_json(self, system_prompt: str, user_prompt: str) -> Dict:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent?key={self.api_key}"
        )
        payload = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {
                "temperature": 0.0,
                "responseMimeType": "application/json",
            },
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        return json.loads(text)

    def triage(self, question: str) -> TriageResult:
        try:
            raw = self._generate_json(TRIAGE_SYSTEM_PROMPT, f"User query: {question}")
            return TriageResult.model_validate(raw)
        except (urllib.error.URLError, KeyError, ValueError):
            return self._fallback.triage(question)

    def synthesize(
        self,
        question: str,
        retrieved: List[RetrievedChunk],
        min_similarity: float,
    ) -> DraftResponse:
        passages_xml = format_passages_xml(retrieved)
        user_prompt = f"User Question: {question}\n\n{passages_xml}"
        try:
            raw = self._generate_json(GROUNDED_SYNTHESIS_SYSTEM_PROMPT, user_prompt)
            return DraftResponse.model_validate(raw)
        except (urllib.error.URLError, KeyError, ValueError):
            return self._fallback.synthesize(question, retrieved, min_similarity)


def create_llm_client(provider: str | None = None, env_path: Optional[Path] = None) -> LLMClient:
    """Load .env and build the configured LLM backend (defaults safely to LocalGroundedClient)."""
    load_env_file(env_path)
    selected = (provider or os.getenv("FAQ_LLM_PROVIDER", "local_grounded")).lower().strip()
    if selected == "openrouter":
        or_key = os.getenv("OPENROUTER_API_KEY", "").strip() or os.getenv("OPENAI_API_KEY", "").strip()
        or_base = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1").strip()
        or_model = os.getenv("OPENROUTER_MODEL", "deepseek/deepseek-v4.1-flash-1017").strip()
        if or_key:
            return OpenAICompatibleClient(
                api_key=or_key,
                model=or_model,
                base_url=or_base,
                provider_name=f"openrouter ({or_model})",
            )
    if selected in ("openai", "openai_compatible"):
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").strip()
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
        if api_key or "localhost" in base_url or "127.0.0.1" in base_url:
            return OpenAICompatibleClient(
                api_key=api_key or "ollama",
                model=model,
                base_url=base_url,
                provider_name=f"{selected} ({model})",
            )
    if selected == "gemini":
        gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
        gemini_model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
        if gemini_key:
            return GeminiClient(api_key=gemini_key, model=gemini_model)
    return LocalGroundedClient()
