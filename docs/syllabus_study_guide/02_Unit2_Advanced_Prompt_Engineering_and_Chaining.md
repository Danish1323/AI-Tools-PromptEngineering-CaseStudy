# Study Guide 02 — Unit 2: Advanced Prompt Engineering, Task Decomposition & Chaining

> **Course Coverage:** Syllabus Unit 2 (`Unit 2.png`) + Professor Study Notes (`AI Tool Selection & Advanced Prompt Engineering.pdf` Slides 12–23 & `Advanced Prompt Engineering_ Task Decomposition & Prompt Chaining.pdf` Slides 1–12).

---

## 1. Why Basic Prompts Fail: The "Vague Intern" Analogy

Imagine telling a brand-new intern: *"Review our security rules and tell me what's wrong."*
What happens? They guess who the audience is, miss your compliance standards, ramble for 3 pages, and invent assumptions to fill gaps!
Now compare telling them: *"Act as a Principal AWS Security Auditor. Inspect these 3 IAM JSON policies for a fintech API under SOC 2. List only excessive permissions in a 3-column table, max 150 words, and flag anything needing manual verification."*

That transformation — turning guesswork into **deterministic, machine-ready instructions** — is **Advanced Prompt Engineering**.

---

## 2. The 6 Core Building Blocks of Prompt Architecture (Slides 13–19)

Every professional prompt should be engineered using these **6 Building Blocks** (memorize this order for exams!):

| # | Building Block | Purpose | Example |
| :--- | :--- | :--- | :--- |
| **1** | **Role (Persona)** | Sets expertise, vocabulary, and evaluation lens (*who* the AI acts as). | `"Act as a Senior Data Analyst."` / `"Act as a Principal Cybersecurity Auditor specializing in AWS IAM."` |
| **2** | **Context (Grounding)** | Supplies background facts, environment, and constraints (*what situation* it is in). | `"Quarterly revenue dataset for an enterprise SaaS company under SOC 2 compliance."` |
| **3** | **Task** | Clear action verb stating exactly what to compute or produce. | `"Identify the top 3 customer churn drivers and generate an executive summary."` |
| **4** | **Constraints** | **Negative bounds** & limits preventing fluff, guessing, and length drift. | `"No conversational preamble. No speculation; base findings ONLY on supplied data. Max 100 words."` |
| **5** | **Examples (Few-Shot)** | Concrete input -> output sample showing the exact pattern to mimic. | `"Categorize 'late delivery' under Delivery Issues."` |
| **6** | **Output Format (Schema)** | Enforces exact layout so humans or downstream code can parse it reliably. | `"Return valid JSON with keys: 'drivers', 'metrics', 'summary'."` |

### Precision Control Techniques (Slide 18)
Two levers lock down unruly LLM prose:
1. **Negative Constraints:**
   * *No Conversational Filler:* Never write `"Sure! Here is your analysis:"`.
   * *No Speculation:* Strictly restrict facts to provided text; flag uncertainty instead of guessing.
   * *Token / Word Limits:* Hard cap (e.g., max 100 or 150 words).
2. **Structured Output Enforcers:**
   * *JSON Schema:* Enforce exact key names and types (`str`, `bool`, `list`).
   * *Markdown Tables:* Mandatory column headers (`Complaint | Evidence | Recommended Action`).
   * *XML Tags:* Separate prompt components cleanly (`<role>`, `<context>`, `<retrieved_passages>`, `<constraints>`) so the model never confuses user text with system instructions!

### Before vs. After Prompt Comparison (Slide 16 & Slide 18)
* **Before (Basic):** `"Analyze these customer complaints and suggest improvements."` -> Result: rambling essay, inconsistent format, invented assumptions.
* **After (Precision-Controlled):** `"Analyze only the supplied complaints. Do not speculate or add conversational introductions. Return a Markdown table with columns: Complaint, Evidence, and Recommended Action. Limit the response to 150 words."` -> Result: concise, auditable, formatted output ready for business use.

---

## 3. Prompt Iteration & Refinement (Unit 2 + Assignment Rubric)

Nobody writes a perfect prompt on attempt #1. **Prompt Iteration** is systematic debugging:
1. Start with a baseline prompt and run it on sample inputs.
2. Spot exact failure modes (hallucinated facts? wrong format? missed edge case? bloated tone?).
3. Modify **one** structural block at a time (e.g., add a negative constraint, inject a 1-shot example, switch from prose to JSON schema).
4. Record an **Iteration Log** (`Version -> What Changed -> Why -> Output Improvement`). *Note: This directly satisfies the Unit 2 "Prompt Iteration Portfolio" assignment!*

---

## 4. Task Decomposition & Prompt Chaining (PDF 2 — Microsoft Learn Framework)

What happens when a task is huge — e.g., *read a messy customer email, extract entities, check company policy in a Knowledge Base, apply business logic, and write a brand-aligned reply*?

### 4.1 The Monolithic Prompt Breakdown (Slide 2)
Trying to stuff 5 different jobs into **one giant ("monolithic") prompt** fails badly because of three engineering flaws:
1. **High Cognitive Load:** Exceeds single-pass attention limits; instructions near the middle get forgotten.
2. **Opaque Debugging:** When the final answer is wrong, you can't tell *which* sub-step broke.
3. **Format Drift:** Mixing complex reasoning with strict JSON formatting causes syntax errors.

### 4.2 The Decomposed Workflow Solution (Slides 2–5)
Splitting a complex prompt into focused, sequential **micro-prompts** (where each step's output becomes the next step's input):
* Improves reliability by **over 60%**.
* **Benchmark Metric (Slide 5 — Microsoft AI Enterprise Benchmarks):**
  * Monolithic Single Prompt Accuracy: **31.5%**
  * Decomposed Prompt Chaining Accuracy: **84.2%**!

### 4.3 The 3 Core Pillars of Task Decomposition (Slide 3)
1. **Functional Analysis:** Map process dependencies end-to-end; identify exact inputs and expected outputs of every sub-step.
2. **Boundary Isolation:** Separate *reasoning/extraction* steps from *formatting/tone* steps — keep domain logic distinct from presentation syntax.
3. **Interface Contracts:** Define strict data schemas (like JSON or Pydantic models) between steps so Step 1's output plugs seamlessly into Step 2's input!

### 4.4 The Standard 4-Stage Prompt Chaining Pipeline (Slide 4)
```text
[STEP 01: Ingest & Extract] ──(JSON Entities)──► [STEP 02: Analyze & Logic] ──(Logical Flags)──► [STEP 03: Synthesize] ──(Draft Narrative)──► [STEP 04: Format & Render]
```
1. **Step 01 (Ingest & Extract):** Parse raw messy text into structured JSON entities.
2. **Step 02 (Analyze & Logic):** Evaluate extracted entities against business rules / RAG knowledge base.
3. **Step 03 (Synthesize):** Draft narrative grounded on verified logical flags.
4. **Step 04 (Format & Render):** Format final payload into Markdown, HTML, email, or API JSON.

### 4.5 Worked Real-World Case Study: Support Ticket Automation (Slides 6–7)
Notice how closely this mirrors **Case Study #149**:
* **Prompt 1 (Entity Extractor):** Reads raw user message -> extracts `{"product", "urgency", "issue"}` as structured JSON (or in our FAQ assistant: classifies `faq_general` vs `account_specific` vs `injection`!).
* **Prompt 2 (Executor / RAG Solution Lookup):** Queries the Knowledge Base using extracted entities and applies rules.
* **Prompt 3 (Refiner / Customer Drafter):** Synthesizes an empathetic, concise, brand-aligned response grounded strictly on the lookup result.

In code (Slide 7 Pattern):
```python
step1_json = parse_json(llm.run(prompt_extract_entities(user_input)))
step2_data = llm.run(prompt_analyze_rules(step1_json))
final_reply = llm.run(prompt_synthesize(step2_data))
```

---

## 5. Technique Comparison Matrix: Single Prompt vs. CoT vs. Prompt Chaining (Slide 8)

| Technique | How It Works | Latency | Token Cost | Ideal Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Single Prompt** | One prompt directly asks for the final output. | **Low** (1 API call) | **Minimal** | Simple Q&A, grammar fixes, short summaries. |
| **Chain-of-Thought (CoT)** | Prompts the model to *"think step by step"* inside a single response. | **Medium** | **Moderate** | Math problems, logic puzzles, single-pass reasoning. |
| **Prompt Chaining** | Splits the problem across multiple sequential prompts connected by structured data contracts. | **Higher** (Sequential calls) | **Accumulated** | **Enterprise multi-step automation**, RAG verification, support workflows. |

---

## 6. Production Best Practices & Pitfalls (Slides 9–11)

### 4 Best Practices (Microsoft Learn Recommendations)
1. **Enforce JSON Schemas:** Strict JSON outputs between intermediate steps prevent parser crashes.
2. **State Sanitization:** Strip conversational fluff and unused text before passing output into the next chain link.
3. **Step Gate Validation:** Run programmatic checks (e.g., Pydantic validation, confidence thresholds, regex number checks) *between* steps before calling downstream steps!
4. **Fallback Mechanisms:** Auto-retry with corrective instructions when validation fails — or escalate safely to a human!

### 2 Critical Pitfalls & How to Fix Them
| Pitfall | What Goes Wrong | Architectural Fix |
| :--- | :--- | :--- |
| **Over-Decomposition** | Splitting a trivial task into 6 tiny prompts wastes money and latency. | Consolidate tightly coupled trivial steps into a single prompt. |
| **Error Propagation** | A small extraction hallucination in Step 1 snowballs into total failure by Step 4. | Add programmatic **Step Gate Assertions** between every chain link! |

### 3 Core Rules for AI System Design (PDF 1 Summary, Slide 22)
1. Select tools based on reasoning requirements, not model popularity.
2. Always ground contextual data to reduce hallucination.
3. Enforce strict JSON output schemas for downstream automation.

---

## 7. Exam Practice Questions (Unit 2)

1. **Q: List and explain all 6 Core Building Blocks of an advanced prompt with a concrete example.**
   * **Model Answer:** (1) *Role* (who AI acts as, e.g., Senior Data Analyst), (2) *Context* (background situation, e.g., SaaS quarterly churn data), (3) *Task* (action verb, e.g., extract top 3 drivers), (4) *Constraints* (negative rules like no speculation & max 100 words), (5) *Examples* (few-shot mappings), and (6) *Output Format* (JSON schema or Markdown table).
2. **Q: Why does Prompt Chaining jump accuracy from 31.5% to 84.2% compared to monolithic prompts?**
   * **Model Answer:** Monolithic prompts suffer from high cognitive load, opaque debugging, and format drift. Prompt chaining applies *Functional Analysis*, *Boundary Isolation* (separating logic from formatting), and *Interface Contracts* (strict JSON handoffs) with programmatic step-gate validation between calls, eliminating cascading confusion.
3. **Q: When should you choose Single Prompt vs. Chain-of-Thought vs. Prompt Chaining?**
   * **Model Answer:** Single Prompt for fast, low-cost simple tasks (rewriting an email); Chain-of-Thought for single-pass math/logic deduction; Prompt Chaining for multi-stage enterprise pipelines needing tool/KB lookups, validation gates, and deterministic formatting.
