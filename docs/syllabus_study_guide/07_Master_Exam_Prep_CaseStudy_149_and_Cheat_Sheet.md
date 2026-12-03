# Study Guide 07 — Master Exam Cheat Sheet, Viva Q&A & Case Study #149 Blueprint

> **How to use this document:** Read Guides 01–06 for deep mastery; keep **Guide 07** open on exam morning and before your **Case Study #149 Viva / Practical Demo**. Every key formula, acronym, comparison table, and high-probability exam question is condensed here!

---

## 1. The Entire 5-Unit Syllabus on One Screen

```text
UNIT 1 (Foundations)   ──► Pick the right AI tier via 4 Dimensions (Complexity, Context, Accuracy, Schema)
                                │
UNIT 2 (Prompting)     ──► Structure prompts (Role, Context, Task, Constraints, Examples, Format) + Chain Steps (84.2% vs 31.5%)
                                │
UNIT 3 (Applications)  ──► Centaur vs Cyborg + 10 Specialized Tools + Safe AI Coding (Small Steps + Tests + Secret Hygiene)
                                │
UNIT 4 (Workflows)     ──► 4-Stage Pipeline (Input -> Processing -> Validation -> Output) + Trigger->AI->Action->Monitor
                                │
UNIT 5 (Eval & Ethics) ──► Claim-by-Claim Verification + Responsible AI (Bias, Privacy, Copyright, Ethics, HITL/HOTL/HIC) + MCP
```

---

## 2. Master Acronym & Formula Cheat Sheet

| Term / Formula | Exact Expansion / Equation | One-Line Exam Explanation |
| :--- | :--- | :--- |
| **LLM** | Large Language Model | Next-token pattern predictor, NOT a verified fact database. |
| **RAG** | Retrieval-Augmented Generation | Fetches exact relevant KB chunks first, then grounds the LLM answer strictly on them. |
| **GIGO** | Garbage In, Garbage Out | Output quality is capped by input preparation (`Collect -> Clean -> Structure -> Protect`). |
| **CoT** | Chain-of-Thought | Asking an LLM to reason step-by-step inside one single call (good for math/logic). |
| **BM25 + RRF** | Best Matching 25 + Reciprocal Rank Fusion | Hybrid keyword + vector search merging ranks via $\sum \frac{1}{60 + \text{rank}}$. |
| **Jagged Frontier** | Uneven AI capability boundary | AI excels effortlessly at hard prose while failing simple counting/citations right beside it. |
| **HITL / HOTL / HIC** | Human-in-the-Loop / on-the-Loop / in-Command | Approve before action / Monitor & intervene / Hold overall organizational policy authority. |
| **MCP** | Model Context Protocol | Open JSON-RPC standard ("USB-C for AI") connecting Host -> Client -> Server -> Resources. |
| **New Productivity Formula** | $\text{Human Expertise} + \text{Specialised AI Tools} + \text{Verification \& Responsibility}$ | How AI-literate professionals create trusted outcomes. |
| **Responsible Decision Equation** | $\text{AI Recommendation} + \text{Human Judgment} = \text{Responsible Decision-Making}$ | Why accountability always stays with humans. |

---

## 3. Master Comparison Tables (High-Frequency Exam Questions!)

### Table 1: Model Tiers (Unit 1)
| Tier | Best For | Latency / Cost | Examples |
| :--- | :--- | :--- | :--- |
| **Reasoning Models** | Multi-step debugging, strategy, architecture | Slower / Higher | OpenAI `o`-series, Claude Sonnet, Gemini Reasoning |
| **High-Speed LLMs** | High-volume chat, summaries, classification | Milliseconds / Low | GPT-4o mini, Gemini Flash, Claude Haiku, Groq |
| **Specialized & Local** | Proprietary code, strict privacy, edge | Self-hosted control | Qwen Coder, Meta Llama (via Ollama) |

### Table 2: Single Prompt vs. CoT vs. Prompt Chaining (Unit 2)
* **Single Prompt:** 1 call, lowest cost/latency -> trivial summaries/rewrites.
* **Chain-of-Thought (CoT):** 1 call with reasoning steps -> math/logic problems.
* **Prompt Chaining:** Multiple sequential JSON-contracted calls -> enterprise RAG/automation (**84.2%** vs **31.5%** monolithic accuracy!).

### Table 3: Rule-Based vs. Intelligent Automation (Unit 4)
* **Rule-Based:** Rigid `"if X then Y"`, requires clean structured fields, fails on natural text.
* **Intelligent:** `Trigger -> AI (Classify/Extract/Summarize/Generate) -> Validate -> Action -> Monitor`, handles messy human text safely.

### Table 4: No-Code vs. Low-Code Platforms (Unit 4)
* **No-Code (`Zapier`, `Make`, `Power Automate`):** Drag-and-drop visual connectors; zero code; quick to build.
* **Low-Code (`n8n`, `Google Apps Script`, Python):** Visual + Python/JS custom logic, better privacy (self-hostable), custom error handling.

---

## 4. How Case Study #149 Implements ALL 5 Syllabus Units

If an examiner asks *"Explain how your Case Study #149 project applies concepts from Units 1–5"*, use this exact map:

| Syllabus Unit | Concept Applied Inside Case Study #149 | Exact File Location |
| :--- | :--- | :--- |
| **Unit 1** | Context vs Accuracy trade-off solved via Hybrid RAG instead of context stuffing; Pluggable Model Adapter. | [retriever.py](file:///Users/danishshaikh1423/AI%20tools%20and%20prompt%20engineering%20Case%20Study/src/faq_assistant/retriever.py), [llm_client.py](file:///Users/danishshaikh1423/AI%20tools%20and%20prompt%20engineering%20Case%20Study/src/faq_assistant/llm_client.py) |
| **Unit 2** | 6-Block Structured Prompts (`Role, Context, Task, Constraints, Examples, Output Format`), XML tags, 3-Step Prompt Chain + Pydantic JSON Contracts. | [prompts.py](file:///Users/danishshaikh1423/AI%20tools%20and%20prompt%20engineering%20Case%20Study/src/faq_assistant/prompts.py), [models.py](file:///Users/danishshaikh1423/AI%20tools%20and%20prompt%20engineering%20Case%20Study/src/faq_assistant/models.py) |
| **Unit 3** | Safe AI-Assisted Coding (modular Python, `unittest` suite covering edge cases, zero hardcoded secrets via `.env.example`). | [test_faq_pipeline.py](file:///Users/danishshaikh1423/AI%20tools%20and%20prompt%20engineering%20Case%20Study/tests/test_faq_pipeline.py) |
| **Unit 4** | 4-Stage Workflow (`Input/Triage -> Retrieve/Synthesize -> Verify Gate -> Output/Escalate`), Flowchart Mapping, KB Gap Automation Log. | [pipeline.py](file:///Users/danishshaikh1423/AI%20tools%20and%20prompt%20engineering%20Case%20Study/src/faq_assistant/pipeline.py), [gap_logger.py](file:///Users/danishshaikh1423/AI%20tools%20and%20prompt%20engineering%20Case%20Study/src/faq_assistant/gap_logger.py) |
| **Unit 5** | Claim-by-Claim Verification (`verify_draft`), Citation Integrity, Outdated & Conflict Escalation (HITL), Privacy Triage (`ACCOUNT_SPECIFIC`), 24-case Audit Sheet. | [evaluator.py](file:///Users/danishshaikh1423/AI%20tools%20and%20prompt%20engineering%20Case%20Study/src/faq_assistant/evaluator.py), [04_accuracy_and_citation_verification_sheet.md](file:///Users/danishshaikh1423/AI%20tools%20and%20prompt%20engineering%20Case%20Study/deliverables/04_accuracy_and_citation_verification_sheet.md) |

---

## 5. Top 12 Viva & Exam Questions with Pro Model Answers

1. **Q: Why did you use Hybrid Search (BM25 + TF-IDF Cosine + RRF) instead of keyword search alone?**
   * **A:** Pure keyword search misses synonyms/conceptual context, while dense vector similarity alone can miss exact error codes and headers (`429`, `HMAC-SHA256`, `NC-123`). Hybrid retrieval fuses both via scale-invariant **Reciprocal Rank Fusion (RRF)**, giving `100%` Hit@4 and `1.000` MRR on our benchmark.
2. **Q: How do you guarantee your assistant does not hallucinate features, policies, or fake URLs?**
   * **A:** Three layers: (1) Strict negative constraints + XML-wrapped `<retrieved_passages>` in synthesis, (2) a **Relevance & Subject-Coverage Gate** rejecting queries whose core terms lack grounding, and (3) a programmatic **Stage 3 Claim Verifier** checking `>=45%` token overlap, `100%` numeric exact match, and verifying every cited `article_id` and `url` exists in retrieved chunks.
3. **Q: How does the system handle two contradictory help-centre articles (`KB-004` vs `KB-008`)?**
   * **A:** Both articles share `conflict_group: guest_pricing`. When retrieval pulls chunks from >=2 distinct articles in the same `conflict_group`, the assistant refuses to guess one winner, cites BOTH sources transparently, flags `ESCALATED_CONFLICTING`, routes to **Policy & Billing Operations**, and logs the gap for documentation cleanup.
4. **Q: What happens when a user asks about a deprecated feature (`KB-009` API v1 XML)?**
   * **A:** `KB-009` carries `status: outdated` and `superseded_by: KB-003`. When retrieved as top match, the pipeline refuses to recommend retired steps, warns that the article is deprecated, points to `KB-003`, and escalates to **Migration & Docs Maintenance**.
5. **Q: Why escalate account-specific queries at Stage 1 instead of running RAG first?**
   * **A:** Public help articles cannot answer personal invoice charges or workspace API keys, and sending private queries further wastes compute and risks privacy confusion. Stage 1 Triage intercepts personal billing/account queries immediately and routes to **Authenticated Support Tier-2**.
6. **Q: How are unanswered questions captured to improve the Knowledge Base?**
   * **A:** Every escalated or low-confidence query invokes `KnowledgeGapLogger.log_gap()`, writing a timestamped JSONL entry to `outputs/kb_gaps_log.jsonl` with top candidate articles, confidence score, and an automated `recommended_kb_action`.
7. **Q: Differentiate Accuracy, Reliability, Completeness, and Relevance.**
   * **A:** *Accuracy* = factually right; *Reliability* = consistently right across repeated runs; *Completeness* = nothing requested omitted; *Relevance* = directly answers what was asked without tangential fluff.
8. **Q: What caused bias in Amazon's recruitment AI even if explicit gender wasn't typed?**
   * **A:** Historical male-dominated hiring data encoded bias via **proxy variables** (college names, women's clubs, career gaps, past job titles).
9. **Q: Why is public code on GitHub NOT automatically free to reuse without restrictions?**
   * **A:** Public visibility ≠ public domain! Open-source licenses (GPL, MIT, Apache) carry copyright and attribution obligations.
10. **Q: Explain the difference between HITL, HOTL, and HIC.**
    * **A:** *HITL* requires human approval before execution (clinical diagnosis); *HOTL* lets AI act while humans monitor and override anomalies (SOC security); *HIC* sets organizational boundaries on where AI can be deployed at all.
11. **Q: What are the 4 symbols in a standard AI workflow map?**
    * **A:** Oval (`Start/End`), Rectangle (`Process/AI step`), Diamond (`Decision/Validation gate`), and Human icon (`Human Review/Approval`).
12. **Q: In MCP, why can a legitimate database query still pose a prompt-injection risk?**
    * **A:** Because **untrusted output** returned inside a database record or webpage can hide adversarial instructions attempting to trick the AI into taking unauthorized actions (**indirect prompt injection**).
