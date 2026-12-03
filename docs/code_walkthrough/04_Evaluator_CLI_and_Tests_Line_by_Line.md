# Walkthrough 04 — Evaluator, Excel Reporting, CLI & Automated Tests

> **Big Picture:** Building an AI assistant without rigorous evaluation is guesswork. This walkthrough explains every single line of:
> 1. `evaluator.py` — Runs 24 benchmark questions, measures Retrieval + Routing + Grounding metrics, and exports Markdown & styled `.xlsx` verification sheets.
> 2. `cli.py` — Provides a clean command-line interface (`-q` and `--interactive`).
> 3. `tests/test_faq_pipeline.py` — Runs automated regression checks so future edits never break safety gates.

---

## Part 1: Evaluation Metrics Explained Simply

| Metric | Formula / Meaning | Why It Matters |
| :--- | :--- | :--- |
| **Retrieval Hit Rate @ K=4** | % of retrieval-targeted questions where ALL expected KB articles appear in the top 4 chunks. | If the retriever misses the right paragraph, the LLM cannot cite it! |
| **Mean Reciprocal Rank (MRR)** | Average of $\frac{1}{\text{rank of first expected article}}$. (`1.0` if rank #1, `0.5` if rank #2). | Rewards putting the *best* source first, minimizing retrieval noise. |
| **Routing Accuracy** | % of cases returning the exact expected `AssistantOutcome` enum. | Verifies triage, conflict, outdated, and refusal gates all trigger properly. |
| **Citation Integrity Rate** | % of cases where every cited `article_id` + `url` matches an approved retrieved source. | Ensures zero fabricated links ("Fake Citations" in Unit 5!). |
| **Hallucination Count** | Number of answered cases where `verify_draft()` caught an unsupported claim or number. | Must be `0` for production deployment! |

---

## Part 2: Line-by-Line Walkthrough of `src/faq_assistant/evaluator.py`

### Lines 1–12: Imports
* `argparse`, `json`, `Path`, `sys`: Standard library tools for CLI flags, JSON parsing, paths, and exit codes.
* `import xlsxwriter`: Third-party library that creates native Microsoft Excel `.xlsx` spreadsheets programmatically with colored cells, wrapped text, and multiple worksheet tabs.

### Lines 15–107: `evaluate_suite(pipeline, test_cases)`
1. **Lines 19–28:** Initializes metric counters (`retrieval_targets`, `hits_at_k`, `mrr_sum`, `routing_correct`, `escalation_correct`, `citation_valid_cases`, `answerable_cases`, `fact_checks_passed`, `hallucination_count`).
2. **Line 30 (`for tc in test_cases:`):** Iterates over every test case loaded from `evals/test_cases.json`.
3. **Lines 31–33:** Executes `pipeline.answer_question(tc["question"], log_gaps=True)` and extracts deduplicated `retrieved_ids` in rank order.
4. **Lines 36–47 (Retrieval Hit@K & MRR):** Only evaluated when `expected_articles` is non-empty (since unanswerable/account-specific queries shouldn't match an article!). Checks `all(art in retrieved_ids for art in expected_articles)` and computes reciprocal rank `1.0 / rank`.
5. **Lines 49–62:** Compares `reply.outcome.value == tc["expected_outcome"]`, checks escalation match, verifies citation integrity (`citation_integrity_ok`), and increments `hallucination_count` if an answer failed verification.
6. **Lines 65–70 (Key-Fact Check):** Confirms every string listed in `required_facts` (like `"600"`, `"429"`, `"HMAC-SHA256"`) appears in `reply.answer.lower()`.
7. **Lines 74–106:** Appends a full audit dictionary to `case_results` and returns `{"summary": summary, "cases": case_results}`.

### Lines 110–145: `write_markdown_verification_sheet(report, out_path)`
Builds a formatted Markdown table for `deliverables/04_accuracy_and_citation_verification_sheet.md` summarizing overall metrics and every individual test case (`TC-01` .. `TC-24`).

### Lines 148–244: `write_excel_verification_sheet(report, gap_log_path, out_path)`
Creates a 3-tab Excel workbook (`04_accuracy_and_citation_verification_sheet.xlsx`):
1. **Formats (Lines 157–162):** Defines reusable styles (`header_fmt` dark slate header, `pass_fmt` soft green, `fail_fmt` soft red, `cell_fmt` wrapped borders, `pct_fmt` percentage `0.0%`).
2. **Sheet 1 — `Executive Summary` (Lines 165–186):** Writes the 10 aggregate KPI rows with percentage formatting.
3. **Sheet 2 — `Verification Matrix` (Lines 189–221):** Sets column widths (`[10, 22, 42, ...]`), writes 13 audit columns, and color-codes the final `Status` column green (`PASS`) or red (`FAIL`).
4. **Sheet 3 — `KB Gaps Captured` (Lines 224–242):** Reads `outputs/kb_gaps_log.jsonl` line-by-line, parses each JSON object, and records every captured gap with its `recommended_kb_action`.
5. **Line 244 (`workbook.close()`):** Flushes and saves the binary `.xlsx` file to disk.

### Lines 247–274: `main()`
Resolves paths relative to `Path(__file__).resolve().parents[2]` (two folders up from `src/faq_assistant/evaluator.py` = the repository root), clears any stale `kb_gaps_log.jsonl` for a clean benchmark run, runs `evaluate_suite`, writes JSON + Markdown + Excel outputs, and prints the summary JSON!

---

## Part 3: Line-by-Line Walkthrough of `src/faq_assistant/cli.py`

* **`default_project_root()` (Lines 11–13):** Uses `Path(__file__).resolve().parents[2]` so running the CLI from *any* directory still finds `knowledge_base/`.
* **`print_reply(reply)` (Lines 16–32):** Prints a clean terminal report showing Question, Outcome, Confidence Score, Grounding Score, Answer, Citations, and (if escalated) Escalation Queue + Reason + KB Gap status.
* **`main(argv=None)` (Lines 35–82):**
  * Creates an `argparse.ArgumentParser` supporting `-q / --question`, `--interactive`, `--kb-dir`, and `--gap-log`.
  * Instantiates `FAQPipeline` once.
  * Handles single-shot queries (`if args.question:`) OR an interactive `while True:` loop catching `EOFError` / `KeyboardInterrupt` (`Ctrl+C` / `Ctrl+D`) gracefully without crashing!

---

## Part 4: Line-by-Line Walkthrough of `tests/test_faq_pipeline.py`

* **Lines 15–22 (`setUp` and `tearDown`):** Before **each** test method, Python's `unittest.TestCase` automatically runs `setUp()`, creating an isolated temporary folder (`tempfile.TemporaryDirectory()`) for `gaps.jsonl` so tests never pollute real project outputs! After each test finishes, `tearDown()` deletes that temporary directory cleanly.
* **Lines 24–94 (The 8 Test Methods):**
  1. `test_kb_loads_all_articles_and_chunks` — Confirms all `>= 9` KB files load and split into chunks.
  2. `test_answerable_question_returns_grounded_citations` — Asserts `ANSWERED`, `escalated=False`, `grounding_score == 1.0`, facts `"600"` and `"429"`, and citation `KB-003`.
  3. `test_unanswerable_question_escalates_and_logs_gap` — Asserts `ESCALATED_LOW_CONFIDENCE` and verifies `gaps.jsonl` was written.
  4. `test_conflicting_articles_trigger_conflict_escalation` — Asserts `ESCALATED_CONFLICTING` and verifies BOTH `KB-004` and `KB-008` are cited.
  5. `test_outdated_article_refuses_retired_instructions` — Asserts `ESCALATED_OUTDATED` and `"OUTDATED"` warning.
  6. `test_account_specific_triage_blocks_kb_lookup` — Asserts `QueryIntent.ACCOUNT_SPECIFIC` and immediate escalation.
  7. `test_prompt_injection_escalates_immediately` — Asserts `QueryIntent.ADVERSARIAL_OR_INJECTION` and `ESCALATED_MISLEADING`.
  8. `test_full_24_case_evaluation_passes_targets` — Runs the entire 24-case evaluation suite end-to-end and asserts `hallucination_count == 0`, `citation_integrity_rate == 1.0`, and `overall_pass_rate >= 0.95`!
