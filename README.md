# Case Study no. 149 — AI-Powered FAQ Knowledge Assistant

A production-structured, beginner-friendly **Hybrid RAG + Prompt Chaining + Claim-Verification** FAQ assistant built in Python for **NovaCloud Workspace** help-centre articles.

---

## Project Architecture

```text
AI tools and prompt engineering Case Study/
├── .env                    # API keys & provider configuration (OpenRouter / OpenAI / Gemini)
├── .venv/                  # uv-managed Python virtual environment
├── app.py                  # Streamlit Chatbot UI, KB Browser, Eval Dashboard & Gap Viewer
├── knowledge_base/         # 9 approved, conflicting, & deprecated Markdown KB articles
├── src/faq_assistant/
│   ├── models.py           # Pydantic v2 data contracts across all 4 workflow stages
│   ├── kb_loader.py        # Frontmatter parser + section-aware overlapping chunker
│   ├── retriever.py        # Hybrid Okapi BM25 + L2 TF-IDF Cosine + Reciprocal Rank Fusion
│   ├── prompts.py          # 6-Block Structured System Prompts + Fallback Templates + XML formatter
│   ├── llm_client.py       # LocalGroundedClient + OpenAI-Compatible REST adapter
│   ├── gap_logger.py       # JSONL knowledge-gap capture for KB editors
│   ├── pipeline.py         # 4-Stage Workflow (Triage -> Retrieve/Synth -> Verify -> Output/Escalate)
│   ├── evaluator.py        # Automated benchmark runner + Markdown & Excel report generator
│   └── cli.py              # Interactive and single-query CLI
├── evals/test_cases.json   # 24 golden evaluation cases across 6 categories
├── tests/                  # Automated unittest / pytest suite
├── deliverables/           # Workflow diagrams, prompts, test specs, & verification sheets (.md + .xlsx)
├── outputs/                # Generated eval_results.json & kb_gaps_log.jsonl
└── docs/
    ├── code_walkthrough/   # Line-by-line beginner-to-pro code & tool explanations
    └── syllabus_study_guide/ # 7 comprehensive exam-prep docs covering Units 1-5 + all 11 PDFs
```

---

## Quick Start Commands (`uv` Virtual Environment)

Activate the `uv` virtual environment first (`source .venv/bin/activate`) or invoke `.venv/bin/...` directly:

### 1. Launch the Streamlit Web Chatbot UI (Recommended!)
```bash
.venv/bin/streamlit run app.py
```

### 2. Ask a single question via CLI
```bash
.venv/bin/faq-assistant -q "What is the API rate limit on the Business plan?"
```

### 3. Interactive Q&A session (Terminal)
```bash
.venv/bin/faq-assistant --interactive
```

### 4. Run the 24-case evaluation & generate Verification Sheets (`.md` + `.xlsx`)
```bash
.venv/bin/faq-eval
```

### 5. Run unit & integration tests
```bash
.venv/bin/pytest -v
```

### 5. Optional: Switch to live OpenAI or local Ollama LLM
```bash
export FAQ_LLM_PROVIDER=openai_compatible
export OPENAI_API_KEY=your_key_here
export OPENAI_MODEL=gpt-4o-mini
uv run faq-assistant --interactive
```
