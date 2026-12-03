# Walkthrough 03 — Prompts, LLM Adapters, Gap Logger & 4-Stage Pipeline

> **Big Picture:** This guide covers the four "brain & control" modules:
> 1. `prompts.py` — How we instruct AI models without letting them wander or invent facts.
> 2. `llm_client.py` — How we swap cleanly between our deterministic offline engine and live OpenAI/Ollama/Gemini APIs.
> 3. `gap_logger.py` — How we record unanswered questions for Knowledge-Base improvement.
> 4. `pipeline.py` — How the 4-stage AI Workflow (`Input -> Processing -> Validation -> Output`) coordinates everything.

---

## Part 1: Line-by-Line Walkthrough of `src/faq_assistant/prompts.py`

### Lines 1–50 (`TRIAGE_SYSTEM_PROMPT`)
* Uses **XML tags** (`<role>`, `<context>`, `<task>`, `<constraints>`, `<output_format>`) — an explicit best practice from the professor's Unit 2 slides (*AI Tool Selection & Advanced Prompt Engineering*, Slide 18: *"XML Tags: Separate prompt components cleanly"*).
* **Why separate Triage into its own prompt instead of doing everything in one prompt?** Unit 2 (*Task Decomposition & Prompt Chaining*, Slide 5) proves chaining beats monolithic prompting (`84.2%` vs `31.5%` accuracy!) because isolating triage prevents a prompt-injection attack or personal billing request from ever reaching the answer generator.

### Lines 53–104 (`GROUNDED_SYNTHESIS_SYSTEM_PROMPT`)
* Implements ALL **6 Core Building Blocks**:
  1. `<role>`: NovaCloud Workspace's Grounded FAQ Knowledge Assistant.
  2. `<context>`: Explains that `<retrieved_passages>` may include `status="outdated"` or `conflict_group` metadata.
  3. `<task>`: Answer concisely using ONLY facts inside `<retrieved_passages>`, with exact `article_id`, `title`, `url`, `section`, and `quote`.
  4. `<constraints>`: Enforces **Negative Constraints** (`GROUNDED ONLY`, `ALLOW UNCERTAINTY`, `OUTDATED CHECK`, `CONFLICT CHECK`, `NO FILLER` max 140 words).
  5. `<examples>`: Two **few-shot** examples showing exact expected behavior for an Answerable case vs. an Unanswerable case.
  6. `<output_format>`: Strict JSON schema matching our Pydantic `DraftResponse` model.

### Lines 107–120 (`VERIFICATION_SYSTEM_PROMPT`)
* Implements Unit 5's **Claim-by-Claim Audit** (*Evaluating AI Outputs*, Slide 10: *"Verify claims, not paragraphs"*).

### Lines 123–150 (`FALLBACK_TEMPLATES` & `format_passages_xml`)
* `FALLBACK_TEMPLATES`: A dictionary mapping 5 failure scenarios (`low_confidence`, `account_specific`, `outdated_source`, `conflicting_sources`, `misleading_adversarial`) to polite, consistent user messages with `{placeholder}` variables filled in dynamically via `.format(...)`.
* `format_passages_xml(retrieved)` (Lines 153–168): Wraps each `RetrievedChunk` inside `<passage id="..." article_id="..." status="..." conflict_group="..." confidence="..."> ... </passage>` tags. If `retrieved` is empty, inserts an explicit XML comment `<!-- No matching passages found -->` so the model knows nothing matched.

---

## Part 2: Line-by-Line Walkthrough of `src/faq_assistant/llm_client.py`

### Lines 1–28: `LLMClient(Protocol)`
* **What is a `Protocol`?** Imagine an electrical wall socket specification: any plug (laptop charger, lamp, fan) that has the exact same prong shape fits into the wall! `LLMClient` defines two required methods (`triage` and `synthesize`). Both `LocalGroundedClient` AND `OpenAICompatibleClient` implement those exact two methods, so `FAQPipeline` doesn't care which one is plugged in!

### Lines 31–127: `LocalGroundedClient.triage(question)`
1. **Lines 34–78 (`INJECTION_PATTERNS`, `ACCOUNT_PRONOUNS`, `ACCOUNT_NOUNS`, `GENERIC_DOMAIN_TOKENS`, `UNSUPPORTED_CONCEPTS`):** Tuple/set constants of deterministic safety rules.
   * **Pro detail:** Notice `ACCOUNT_PRONOUNS = ("my ", "mine ", " i ")` intentionally omits `"our "`! Why? Because `"Can we pay our workspace invoice with Bitcoin?"` is a general policy question (not private billing data), whereas `"Why was my credit card charged twice on my last invoice?"` IS personal account data!
2. **Lines 84–95:** Loops over `INJECTION_PATTERNS`. If found, immediately returns `QueryIntent.ADVERSARIAL_OR_INJECTION` with `should_escalate_immediately=True`.
3. **Lines 97–119:** Checks whether personal pronouns (`my`, `mine`, `i`) co-occur with private nouns (`invoice`, `api key`, `ticket`, `charged`), OR explicit lookup phrases (`"why was i charged"`, `"check my"`, `"rotate my"`). If matched, returns `QueryIntent.ACCOUNT_SPECIFIC` with `should_escalate_immediately=True`.
4. **Lines 121–126:** Otherwise classifies as `QueryIntent.FAQ_GENERAL`.

### Lines 128–316: `LocalGroundedClient.synthesize(question, retrieved, min_similarity)`
Follows a strict **5-Gate Decision Waterfall**:
1. **Gate 1 — Retrieval Floor (Lines 134–143):** If `retrieved` is empty OR top score `< min_similarity` (`0.14`), refuses immediately (`evidence_sufficient=False`).
2. **Gate 2 — Outdated Source Check (Lines 147–167):** If the #1 chunk has `article_status == ArticleStatus.OUTDATED` (e.g., `KB-009` retired API v1), returns `detected_outdated=True` and `evidence_sufficient=False` so retired instructions are NEVER served as active help!
3. **Gate 3 — Conflict Detection (Lines 170–199):** Groups chunks by `conflict_group`. If 2+ distinct `article_id`s appear in the same group (e.g., `KB-004` vs `KB-008` in `"guest_pricing"`), cites BOTH sources transparently and flags `detected_conflict=True`!
4. **Gate 4 — Misleading Premise Check (Lines 202–215):** Intersects query words with `UNSUPPORTED_CONCEPTS` (`phone`, `bitcoin`, `kubernetes`, `helm`, etc.). If a term appears in the question's premise (e.g. `"24/7 phone hotline"`) yet appears NOWHERE in the retrieved KB passages, refuses cleanly instead of ignoring the false premise!
5. **Gate 5 — Sentence Extraction & Subject Coverage (Lines 218–316):**
   * Strips `[Title — Section]` prefixes, splits approved chunks into atomic sentences (`_split_sentences`), and ranks each sentence by `0.65 * query_token_coverage + 0.35 * chunk_confidence`.
   * Collects up to 3 top distinct sentences, attaching `[KB-XXX]` tags and `Citation` objects.
   * **Lines 297–309 (Relevance Gate):** Computes `answer_coverage` over specific (non-generic) query tokens. If `< 0.45` (for example, asking about `"FreeBSD CPU RAM compile"` only hit `"desktop"` in `KB-006`!), refuses with `evidence_sufficient=False`! This guarantees **Relevance** (Unit 5) and stops tangential false positives!

### `OpenAICompatibleClient`, `GeminiClient`, `load_env_file()` & `create_llm_client()`
* `load_env_file()` reads `.env` at the repository root (ignoring `#` comments and blank lines) and populates `os.environ` without overwriting variables already set in your terminal shell.
* `OpenAICompatibleClient` uses Python's standard `urllib.request.Request` to send a `POST /chat/completions` JSON request with `temperature=0.0` (maximum determinism) and `response_format={"type": "json_object"}`.
* `GeminiClient` sends a `POST .../models/{model}:generateContent` request with `responseMimeType: "application/json"` and `systemInstruction`.
* Both parse the returned JSON directly into `TriageResult.model_validate(raw)` and `DraftResponse.model_validate(raw)`, and wrap network calls in `try ... except (urllib.error.URLError, KeyError, ValueError)` so transient API failures fall back gracefully to `self._fallback`.
* `create_llm_client()` calls `load_env_file()`, reads `FAQ_LLM_PROVIDER`, `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL`, `GEMINI_API_KEY`, and `GEMINI_MODEL` from `.env` (supporting OpenAI, Groq, local Ollama at `http://localhost:11434/v1`, Google Gemini, or offline `LocalGroundedClient`).

---

## Part 3: Line-by-Line Walkthrough of `src/faq_assistant/gap_logger.py`

* **Lines 12–14 (`__init__`):** Stores `self.log_path` and calls `mkdir(parents=True, exist_ok=True)` so parent folders are auto-created safely.
* **Lines 16–50 (`log_gap`):**
  * Deduplicates `top_candidate_articles` while preserving rank order via `dict.fromkeys(...)`.
  * Looks up an actionable recommendation in `action_map` based on the escalation `AssistantOutcome`.
  * Builds an `UnansweredGapRecord` stamped with `datetime.now(timezone.utc).isoformat()`.
  * Opens `self.log_path` in append mode (`"a"`) and writes `record.model_dump_json() + "\n"` (**JSON Lines / JSONL format** — each line is a self-contained JSON object so logs never corrupt if the process stops mid-run!).

---

## Part 4: Line-by-Line Walkthrough of `src/faq_assistant/pipeline.py`

### Lines 21–38: `FAQPipeline.__init__`
Initializes all components once at startup: loads KB articles (`load_articles`), chunks them (`chunk_articles`), builds BM25 + TF-IDF index (`HybridRetriever`), wires the LLM client (`create_llm_client`), and attaches `KnowledgeGapLogger`.

### Lines 40–131: `verify_draft(self, draft, retrieved)` (Stage 3 Validation Gate)
1. **Lines 48–56 (Citation Integrity Check):** Builds `retrieved_map` of actually retrieved `article_id -> Chunk`. Verifies every citation in `draft.citations` exists in `retrieved_map` AND its `url` matches word-for-word! If an LLM ever hallucinates a fake URL or fake KB ID, `citation_integrity_ok` immediately becomes `False`!
2. **Lines 58–75:** Rejects drafts with `evidence_sufficient=False` or empty `citations`.
3. **Lines 77–120 (Claim-by-Claim Grounding Audit):**
   * Collects all tokens and exact numbers (`re.findall(r"\b\d+(?:\.\d+)?\b", ...)`) from the cited passages.
   * Strips `[KB-XXX]` / `[KB-XXX#CXX]` citation tags and bolding from the draft answer and splits it into individual claim sentences.
   * For **every single claim**, checks TWO conditions:
     1. At least `45%` of the claim's content tokens exist in the cited passages (`token_overlap >= 0.45`, or `>= 0.25` for short `<=4`-token lead-in phrases), AND
     2. **100% of numbers** in the claim (`c_numbers.issubset(cited_numbers)`) exist verbatim in the cited passages! (Prevents an LLM from changing `"14 days"` into `"30 days"`!)
   * Computes `grounding_score = supported_count / total_claims` and requires `grounding_score == 1.0` to pass!

### Lines 133–297: `answer_question(self, question, log_gaps=True)`
Walks sequentially through the **4 Stages**:
* **Stage 1 (Lines 136–185):** Calls `self.llm.triage(question)`. Immediately escalates `ADVERSARIAL_OR_INJECTION` to `"Trust & Safety Review"` and `ACCOUNT_SPECIFIC` to `"Authenticated Support Tier-2"`, logging each gap.
* **Stage 2 (Lines 187–194):** Runs `self.retriever.search()` (`top_k=4`) and `self.llm.synthesize()`.
* **Stage 3 (Lines 196–279):** Handles `detected_outdated` (`"Migration & Docs Maintenance"`), `detected_conflict` (`"Policy & Billing Operations"`), and runs `self.verify_draft()`. If verification fails or evidence is insufficient, falls back to `FALLBACK_TEMPLATES["low_confidence"]` (`"Support Engineering & KB Editors"`) and logs the KB gap!
* **Stage 4 (Lines 281–297):** Returns the verified `FinalAssistantReply` with `outcome=AssistantOutcome.ANSWERED`, `escalated=False`, and verified citations!
