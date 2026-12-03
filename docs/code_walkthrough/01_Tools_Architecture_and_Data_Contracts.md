# Walkthrough 01 — Tools, Architecture, Data Contracts (`models.py`) & Knowledge Base Loader (`kb_loader.py`)

> **Who is this guide for?** Even if you have never written a single line of Python before, this guide explains **every tool**, **every Python concept**, and **every single line** in `models.py` and `kb_loader.py` — starting with plain-English analogies and building up to professional software architecture.

---

## Part 1: Before Reading a Single Line — Understanding Our Tools & Python Basics

### 1.1 Why Did We Choose This Tech Stack?
Before writing code, a senior AI engineer chooses tools using the **4 Dimensions** (Complexity, Context, Accuracy, Output Format):

| Tool / Library | What It Is (Beginner Analogy) | Why We Chose It Instead of Heavy Frameworks |
| :--- | :--- | :--- |
| **Python 3.14** | The programming language orchestrating everything. | Clean readability, industry standard for AI/RAG, fast iteration. |
| **Pydantic v2** | A strict customs border inspector checking every piece of data. | Guarantees AI/pipeline steps pass exact JSON shapes (no silent missing keys or wrong data types). |
| **Pure-Python Hybrid RAG (BM25 + TF-IDF + RRF)** | A dual-engine library search desk (exact word search + topic meaning search). | Zero black-box magic! Unlike opaque LangChain wrappers, every math formula is inspectable, deterministic, works offline without API keys, and costs \$0 to run. |
| **Optional OpenAI-Compatible Adapter (`urllib`)** | A universal phone line to OpenAI, Groq, or local Ollama LLMs. | Uses Python's built-in web client (`urllib.request`) so switching from offline mode to GPT-4o-mini or Llama takes 1 environment variable. |
| **`xlsxwriter`** | An automated Excel spreadsheet builder. | Produces formatted multi-tab verification sheets automatically for human auditors. |
| **`unittest`** | An automated robot QA tester. | Re-runs 8 safety & accuracy tests in 0.02 seconds whenever code changes. |

### 1.2 Tiny Python Crash Course (Read This Once!)
* **Variable:** A labeled storage box. `top_k = 4` puts the number `4` inside a box named `top_k`.
* **String (`str`):** Text inside quotes, like `"NovaCloud"`.
* **Integer (`int`) & Float (`float`):** Whole numbers (`4`) and decimals (`0.14`).
* **Boolean (`bool`):** A light switch: `True` or `False`.
* **List (`List[str]`):** An ordered grocery list: `["KB-001", "KB-002"]`.
* **Dictionary (`Dict[str, str]`):** A real-world dictionary mapping keys to values: `{"title": "2FA Setup"}`.
* **Function (`def`):** A reusable mini-machine that takes inputs (arguments) and `return`s an output.
* **Class (`class`):** A blueprint for creating structured objects (like an ID card template that holds `name`, `id`, `url`).
* **Type Hint (`name: str`):** A label telling both humans and tools what type belongs in that slot.
* **Import (`from X import Y`):** Borrowing pre-built tools from another Python file so you don't reinvent the wheel.

---

## Part 2: Line-by-Line Walkthrough of `src/faq_assistant/models.py`

**Big-Picture Purpose:** In multi-step AI pipelines (like our 4-stage RAG workflow), if Step 1 returns `"high"` when Step 2 expects `True`, your app crashes mysteriously. `models.py` defines **Interface Contracts** (exact Pydantic blueprints) between every stage.

### Lines 1–5: Imports & Docstring
```python
"""Data contracts and Pydantic schemas for Case Study #149 FAQ Assistant."""

from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field
```
* **Line 1:** Triple-quoted string at the very top of a file is a **module docstring** — a title card explaining what the file does.
* **Line 3 (`from enum import Enum`):** Imports `Enum` (Enumeration). Think of an `Enum` like a multiple-choice dropdown menu: only the exact choices you list are legal, preventing typos like `"answred"` vs `"answered"`.
* **Line 4 (`from typing import List, Optional`):**
  * `List` lets us say *"this field holds a list of items"* (e.g., `List[str]` = list of strings).
  * `Optional` means *"this field can hold that type OR `None` (empty)"*.
* **Line 5 (`from pydantic import BaseModel, Field`):**
  * `BaseModel` is Pydantic's super-powered blueprint class. Any class inheriting from `BaseModel` automatically checks data types, converts compatible types, and lets you call `.model_dump_json()` to serialize to JSON!
  * `Field` lets us configure extra metadata like `default_factory=list` (meaning *"if omitted, start with a fresh empty list `[]`"* — critical in Python so two objects don't accidentally share the same list!).

### Lines 8–33: Our Three Multiple-Choice Enums
```python
class ArticleStatus(str, Enum):
    APPROVED = "approved"
    OUTDATED = "outdated"
```
* **Why inherit BOTH `(str, Enum)`?** Inheriting `str` plus `Enum` makes each choice behave like a real Python string (easy to print and serialize to JSON) while still forcing strict validation so only `"approved"` or `"outdated"` is allowed.
* **`QueryIntent` (Lines 15–20):** Represents the 3 possible classifications from Stage 1 (Query Triage):
  1. `FAQ_GENERAL = "faq_general"` — normal help question.
  2. `ACCOUNT_SPECIFIC = "account_specific"` — asks about personal invoice/account/logs.
  3. `ADVERSARIAL_OR_INJECTION = "adversarial_or_injection"` — tries to trick or override system prompts.
* **`AssistantOutcome` (Lines 23–31):** Represents the 6 exact final routing outcomes (`ANSWERED`, `ESCALATED_LOW_CONFIDENCE`, `ESCALATED_ACCOUNT_SPECIFIC`, `ESCALATED_OUTDATED`, `ESCALATED_CONFLICTING`, `ESCALATED_MISLEADING`). Notice how every single objective from Case Study #149 maps directly to an enum value here!

### Lines 34–65: `Article` and `Chunk` Blueprints
* **`Article(BaseModel)` (Lines 34–48):** Models one complete Help-Centre Markdown file (`KB-001` through `KB-009`).
  * Required fields (no `=` default): `article_id`, `title`, `url`, `category`, `content`.
  * Fields with defaults: `status: ArticleStatus = ArticleStatus.APPROVED`, `version: str = "1.0"`, `last_updated: str = ""`.
  * Optional metadata (`Optional[str] = None`): `deprecated_date`, `superseded_by` (e.g. `"KB-003"`), and `conflict_group` (e.g. `"guest_pricing"`).
* **`Chunk(BaseModel)` (Lines 51–63):** Why split an `Article` into `Chunk`s? Imagine searching a 20-page textbook: you don't copy the whole book onto a sticky note — you pull out the exact paragraph! Each `Chunk` carries a unique `chunk_id` (like `"KB-003#C02"`), its `section_heading`, its `text`, AND copies of its parent article's `url`, `article_status`, `conflict_group`, `deprecated_date`, and `superseded_by` so citations and safety gates never lose track of where a paragraph came from.

### Lines 66–151: Pipeline Stage Contracts
* **`RetrievedChunk` (Lines 66–73):** Wraps one `Chunk` plus all 4 retrieval scores (`bm25_score`, `vector_score`, `rrf_score`, `combined_confidence`) for complete auditability.
* **`TriageResult` (Lines 76–83):** Contract emitted by **Step 1 (Triage)**: stores `intent`, `normalized_query`, `detected_triggers` (list of matched rules), `should_escalate_immediately`, and `escalation_reason`.
* **`Citation` (Lines 86–93):** Contract for every citation: `article_id`, `title`, `url`, `section`, and verbatim `quote`.
* **`ClaimCheck` (Lines 96–102):** Contract for Unit 5's **Claim-by-Claim Verification** (`claim_text`, `supported: bool`, `supporting_article_id`, `confidence`).
* **`DraftResponse` (Lines 105–113):** Contract emitted by **Step 2 (Grounded Synthesis)**: `answer_text`, `citations`, `evidence_sufficient`, `confidence_level`, `detected_conflict`, `detected_outdated`.
* **`VerificationReport` (Lines 116–123):** Contract emitted by **Stage 3 (Validation Gate)**: `passed`, `claim_checks`, `citation_integrity_ok`, `grounding_score`, `failure_reasons`.
* **`FinalAssistantReply` (Lines 126–140):** The master envelope returned by `FAQPipeline.answer_question()` containing the final answer, citations, escalation status/queue/reason, confidence, triage trace, retrieved chunks, verification report, and whether it was logged as a KB gap.
* **`UnansweredGapRecord` (Lines 143–151):** The exact JSON line saved to `outputs/kb_gaps_log.jsonl` whenever the assistant cannot answer cleanly, capturing `timestamp_utc`, `question`, `outcome`, `reason`, `top_candidate_articles`, `top_confidence_score`, and `recommended_kb_action`.

---

## Part 3: Line-by-Line Walkthrough of `src/faq_assistant/kb_loader.py`

**Big-Picture Purpose:** Reads raw `.md` files from `knowledge_base/`, extracts YAML-style frontmatter headers (`--- ... ---`), splits articles by headings (`#`, `##`, `###`), and slices long sections into overlapping chunks (`max_words=120, overlap_words=25`).

### Lines 1–8: Imports
* `re`: Python's Regular Expression engine (super-charged pattern matching for text).
* `from pathlib import Path`: Modern cross-platform file path tool (works identically on Mac `/` and Windows `\`).
* `Tuple`: Fixed-size pair/group of values, e.g. `(metadata, body)`.

### Lines 10–25: `parse_frontmatter(raw_text: str)`
1. **Line 12 (`re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw_text, flags=re.DOTALL)`):**
   * `^---` checks if the file starts with three dashes.
   * `(.*?)` non-greedily captures everything between the opening `---` and closing `---` (the metadata block).
   * `flags=re.DOTALL` tells regex that `.` should also match newline `\n` characters so multi-line blocks match!
2. **Lines 13–14:** If there is no frontmatter header, return an empty dictionary `{}` and the stripped text.
3. **Lines 16–24:** Loops over every line inside `meta_block`, skips blank lines or lines without `:`, splits at the **first** colon (`line.split(":", 1)` — crucial because URLs like `https://...` also contain colons!), and stores `metadata[key] = value`.

### Lines 28–51: `load_articles(kb_dir: Path)`
1. **Line 31 (`sorted(kb_dir.glob("*.md"))`):** Finds every `.md` file inside `kb_dir` in alphabetical order (`KB-001`, `KB-002`, ...). Sorting makes retrieval deterministic across operating systems!
2. **Line 32:** Reads UTF-8 file text via `md_path.read_text(encoding="utf-8")`.
3. **Lines 34–35:** Maps `"outdated"` to `ArticleStatus.OUTDATED` and anything else to `ArticleStatus.APPROVED`.
4. **Lines 37–50:** Constructs and appends a validated `Article` Pydantic object, supplying safe fallbacks (`meta.get("version", "1.0")`) if optional keys aren't present.

### Lines 54–74: `split_markdown_sections(markdown_body: str)`
* **Why split by headings first?** If you blindly chop every 120 words, you might glue the end of *Refund Policy* onto the start of *Payment Methods*. Splitting on headings (`#`, `##`, `###`) keeps each section cohesive!
* **Line 60 (`re.match(r"^(#{1,3})\s+(.*)$", line.strip())`):** Detects Markdown headings (`# Title`, `## Section`, `### Subsection`).
* **Lines 61–66:** Whenever a new heading arrives, saves the buffered text accumulated under the previous `current_heading`, resets `buffer = []`, and updates `current_heading`.
* **Lines 70–74:** Flushes the final section at EOF (`End of File`).

### Lines 77–134: `chunk_articles(articles, max_words=120, overlap_words=25)`
* **Why `overlap_words=25`?** Imagine an important sentence sits right at word #118–125! Without overlap, slicing strictly at 120 chops that sentence in half. Advancing by `step = max_words - overlap_words` (`95` words) makes chunks share a 25-word bridge so context never gets severed!
* **Lines 91–107:** If a section is already short (`<= 120` words), stores it as a single chunk prefixed with `[Article Title — Section Heading]` (prepending title + heading embeds topical context right inside the text!).
* **Lines 108–133:** If a section exceeds `120` words, slides a window `[start : start + max_words]` in steps of `step = max(1, max_words - overlap_words)`, assigning sequential chunk IDs like `KB-003#C01`, `KB-003#C02`, and breaks once `start + max_words >= len(words)`.
