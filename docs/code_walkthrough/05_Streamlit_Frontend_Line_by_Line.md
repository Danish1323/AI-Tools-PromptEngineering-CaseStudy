# Walkthrough 05 — Streamlit Chat Frontend (`app.py`) Line by Line

> **What is Streamlit?** Normally, turning Python backend code into a web app requires writing separate HTML, CSS, JavaScript, React, and HTTP API routes. **Streamlit** lets you build a complete interactive web dashboard in **100% Python**! Every time you click a button or type in chat, Streamlit re-runs `app.py` top-to-bottom and refreshes the browser UI smoothly.

---

## Line-by-Line Breakdown of `app.py`

### Lines 1–28: Imports & Project Path Constants
* `import pandas as pd`: Pandas turns lists of Python dictionaries into clean spreadsheet-like `DataFrame` tables so Streamlit can render sortable grids (`st.dataframe`).
* `import streamlit as st`: Imports the Streamlit UI library under the standard alias `st`.
* `ROOT_DIR = Path(__file__).resolve().parent`: Finds the root folder dynamically regardless of where you launch `streamlit run app.py` from, then points to `knowledge_base/`, `outputs/kb_gaps_log.jsonl`, `evals/test_cases.json`, and `deliverables/`.

### Lines 30–38: `PRESET_QUESTIONS`
A dictionary mapping short demo button labels (like `"Conflicting Policy (Guest Pricing)"`) to realistic questions covering all 6 evaluation categories. Ideal for live 5-minute class demos!

### Lines 41–55: `get_pipeline(mode, top_k, min_similarity)`
* Calls `load_env_file(ROOT_DIR / ".env")` so OpenRouter / OpenAI / Gemini credentials are always fresh.
* Lets the sidebar radio toggle seamlessly between `"Configured in .env (Auto)"` (your live OpenRouter DeepSeek/GLM key) and `"Offline (local_grounded)"` (zero-API deterministic comparison!).

### Lines 58–112: `render_reply_details(reply_dict)`
Displays everything beneath each assistant chat reply:
* **Lines 65–69 (`st.columns(4)`):** Renders 4 clean KPI cards side-by-side (`Outcome`, `Escalated`, `Retrieval Conf`, `Claim Grounding`).
* **Lines 71–77 (`st.warning(...)`):** If `escalated == True`, renders an amber banner showing the exact human `Escalation Queue`, `Reason`, and whether the gap was logged.
* **Lines 79–88 (`st.expander(...)`):** Collapsible **Source Citations** panel displaying `[article_id] title — section`, URL, and verbatim supporting quote.
* **Lines 90–112 (`4-Stage Workflow Trace`):** Collapsible audit drawer exposing Stage 1 Triage intent/triggers, Stage 2 Retrieved Chunks (`BM25`, `Cosine`, `RRF`, `Confidence`) in a table, and Stage 3 Claim-by-Claim Verification checks!

### Lines 115–265: `main()` — Building the 4-Tab Dashboard
1. **Lines 116–128 (`st.set_page_config` & Header):** Sets browser tab title, robot icon, and `layout="wide"`.
2. **Lines 130–160 (`with st.sidebar:`):** Builds the left control drawer (LLM backend selector, `Top-K` slider, `Min Retrieval Similarity` slider, active provider badge, quick-test preset buttons, and `Clear Chat History`).
3. **Lines 162–163 (`st.session_state["messages"]`):** Remember Streamlit re-runs `app.py` after every click! `st.session_state` acts like persistent browser memory so past chat messages stay on screen across turns.
4. **Lines 165–172 (`st.tabs([...])`):** Splits the UI into 4 organized views:
   * **Tab 1 (`💬 FAQ Assistant Chat`):** Loops through `st.session_state["messages"]` using `st.chat_message(role)`, captures new input via `st.chat_input(...)` or clicked preset buttons, calls `pipeline.answer_question()`, renders the reply, and appends it to `session_state`.
   * **Tab 2 (`📚 Approved Knowledge Base`):** Renders all 9 Markdown articles (`KB-001`..`KB-009`) inside expandable cards labeled `✅ APPROVED` or `⚠️ OUTDATED`.
   * **Tab 3 (`📊 Accuracy & Eval Dashboard`):** Reads `outputs/eval_results.json`, renders 5 summary KPI metrics + all 24 test cases, and includes a primary button (`Re-Run 24-Case Evaluation Now`) that runs the benchmark live and refreshes the Markdown & Excel Verification Sheets!
   * **Tab 4 (`🕳️ Captured KB Gaps Log`):** Parses `outputs/kb_gaps_log.jsonl` line-by-line into a live table showing every unanswered/escalated question and its `recommended_kb_action`.
