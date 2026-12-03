# Study Guide 04 — Unit 4: AI Workflows, Workflow Design & Intelligent Automation

> **Course Coverage:** Syllabus Unit 4 (`Unit 4.png`) + ALL 3 Unit 4 Professor PDFs:
> 1. `Understanding_AI_Workflows.pdf` (17 Slides)
> 2. `AI_Workflow_Design.pdf` (16 Slides)
> 3. `Intelligent_Automation.pdf` (17 Slides)

---

## Part A: Understanding AI Workflows (`Input -> AI Processing -> Validation -> Output`)

### 1. Chatting vs. AI Workflow (Slide 3)
Think of **One-Off Chatting** like cooking dinner without a recipe — maybe tasty today, terrible tomorrow, impossible to hand off to a teammate. An **AI Workflow** is a standardized commercial restaurant kitchen pipeline: repeatable, checked before leaving the kitchen, and auditable!

| One-Off Prompting | Structured AI Workflow |
| :--- | :--- |
| Ask, read, copy-paste manually | Defined repeatable steps from start to finish |
| Quality depends on your mood/moment | Consistent, predictable results every run |
| Hard to repeat or share across a team | Documented, versioned, reusable by anyone |
| Zero validation before use | Automated checks + human review catch errors early |

### 2. The 4-Stage AI Workflow Model (Slides 4–12)

```text
  [1. INPUT] ──► [2. AI PROCESSING] ──► [3. VALIDATION] ──(Pass)──► [4. OUTPUT]
                                              │
                                    (Fail: retry or escalate to human)
```

#### Stage 1: INPUT — *"Output quality is capped by input quality" (Garbage In, Garbage Out)*
Four preparation steps before AI ever sees data:
1. **Collect:** Gather text, PDFs, sheets, forms, emails, or user messages.
2. **Clean:** Strip HTML noise, duplicates, and irrelevant clutter.
3. **Structure:** Add labels, JSON fields, audience, goal, and clear formatting.
4. **Protect:** Remove passwords, API keys, and sensitive PII!

#### Stage 2: AI PROCESSING — *"The model plans and generates; tools fetch data and act"*
Four internal building blocks: **Prompt** (Role, Task, Constraints, Format), **Model** (Reasoning vs Fast vs Specialized), **Tools** (Search, RAG, Calculators, APIs), **Chain** (Sequential sub-prompts).
* **Design Choice Matrix (Slide 8):**
  * **Single Prompt:** Simple 1-step job (*rewrite an email politely*).
  * **Prompt Chain:** Each step feeds the next (*extract -> analyze -> draft -> format*).
  * **Tool-Assisted:** Needs live facts, exact math, or external KB/files (*RAG FAQ lookup or live currency lookup*).

#### Stage 3: VALIDATION — *"Never Trust Blindly: LLMs predict likely words, not guaranteed truths"*
Check **4 dimensions**: (1) **Accuracy** (facts, numbers, citations), (2) **Format** (JSON/table compliance), (3) **Completeness** (all requirements met), (4) **Safety & Ethics** (no PII, bias, or hallucinations).
* **The 4-Step Validation Loop (Slide 11):** `1. Run Automated Checks (schema/length/keywords)` -> `2. Human Review (facts & tone)` -> `3. Decide (Pass -> Output)` -> `4. Correct (Fail -> Retry with corrective prompt or escalate)`. *Rule of thumb: the higher the stakes, the more human review!*

#### Stage 4: OUTPUT — *"Match the output to the audience and the next system"*
Design across **4 dimensions**: **Format** (JSON, report, table, email), **Audience** (manager, customer, downstream software API), **Delivery** (dashboard, email, sheet, webhook), and **Record** (log prompts, versions, and reviewer sign-offs).

### 3. Where Workflows Break (4 Failure Modes, Slide 15)
| Failure Mode | Symptom | Exact Fix |
| :--- | :--- | :--- |
| **Bad Input** | Messy/noisy data in -> garbage out | Clean, deduplicate, and structure inputs first |
| **Overloaded Prompt** | Errors buried inside one giant prompt | Split into focused sequential steps |
| **No Validation** | Hallucinations ship directly to users | Add automated schema/claim checks + human gate |
| **Compounding Errors** | Step 1 error breaks Step 2, 3, 4 | Validate *between* every step |

---

## Part B: AI Workflow Design (Problem Canvas, Tools & Mapping)

> **Golden Principle:** *"Design on paper first; build and test afterwards."*

### The 4-Step Workflow Design Process (Slide 3)
1. **Identify** -> Is AI even the right fit? Fill the Problem Canvas.
2. **Select** -> Choose the simplest tool per step using 6 criteria.
3. **Integrate** -> Write modular prompts connected by strict I/O contracts.
4. **Map** -> Draw a one-page flowchart before writing code!

### Step 1: Good vs. Poor AI Candidates (Slide 4)
* **Good Candidates:** Repetitive & text-heavy, clear inputs/outputs, easy-to-spot errors, high time savings (e.g., drafting replies to routine queries, summarizing weekly notices).
* **Poor Candidates:** High-stakes decisions with zero human review (e.g., assigning final exam grades automatically!), needs 100% deterministic math/exact facts without tools, confidential data with no safe route, or **when a simple deterministic script/rule already solves it cleanly!**

### The 6-Question Problem Canvas (Slide 5)
Before touching ANY AI tool, write down:
1. **User:** Who consumes the output?
2. **Input:** What exact data enters?
3. **Output:** What exact artifact leaves?
4. **Pain Point:** What is slow or error-prone today?
5. **Success:** How will you measure success quantitatively?
6. **Risk:** What is the worst thing that could go wrong?

### Step 2: 6 Criteria Before Picking a Tool (Slides 7–8)
Evaluate every candidate tool on: (1) **Accuracy**, (2) **Context size**, (3) **Speed & Cost**, (4) **Privacy**, (5) **Integration**, (6) **Structured Output reliability**.

### Step 3: Prompt Contracts & Worked Support Email Triage (Slides 9–10)
```text
PROMPT 1 (EXTRACT): Role: Support analyst -> Read email -> Return JSON {"product", "issue", "urgency"}
  └─► VALIDATE: Is JSON valid? Is urgency in {low, medium, high}?
        └─► PROMPT 2 (DRAFT): Using JSON, write polite 80-word reply. Never promise refunds.
              └─► HUMAN REVIEW: Agent approves before sending!
```

### Step 4: Standard Flowchart Mapping Symbols (Slides 11–12)
Every one-page workflow map uses **4 symbols**:
1. **Oval (`Start / End`):** Where the flow begins and finishes.
2. **Rectangle (`Process`):** An action or AI prompt step.
3. **Diamond (`Decision`):** Yes/No or Pass/Fail check (with retry/escalation loop!).
4. **Human Checkpoint (`Human`):** Mandatory human review/approval step.
> **Design Rule:** *"Every AI step has a check; every risky step has a human."*

---

## Part C: Intelligent Automation (`Trigger -> AI Processing -> Action -> Monitor`)

### 1. Rule-Based vs. Intelligent Automation (Slide 3)
* **Rule-Based Automation:** Rigid `"IF subject contains 'URGENT' THEN tag High"`. Needs pristine structured input; shatters on messy human emails (`"hey my billing is broken plz help asap"`).
* **Intelligent Automation:** Inserts an **AI Brain** inside the workflow so software can classify intent, extract entities, summarize, and draft replies from messy real-world text — while keeping checks and human owners!

### 2. Anatomy of an Intelligent Automation (Slides 4–8)
1. **Trigger (What Starts It — 1 starting event):**
   * **Event:** New email, Google Form submission, uploaded PDF.
   * **Schedule:** Every Monday at 9:00 AM or nightly cron.
   * **Webhook / API:** Real-time signal from another app.
   * **Manual:** Button click or slash command.
2. **AI Processing (The Smart Middle):**
   * **Classify** (billing / tech / spam) | **Extract** (name, dates, amount -> JSON) | **Summarise** (long thread -> 5 bullets) | **Generate** (draft reply / report).
3. **Action (Real-World Side Effects):**
   * **Send** (email / Slack / SMS) | **Create/Update** (CRM row, Jira ticket) | **Produce** (report, slide) | **Notify/Route** (alert specialist).
4. **Monitor:** Log every execution, catch failures, alert human owners.

### 3. No-Code vs. Low-Code Platform Landscape (Slides 10–11)
| Style | How It Works | Platforms | Best For |
| :--- | :--- | :--- | :--- |
| **No-Code** | Drag-and-drop visual connectors, zero programming | **Zapier**, **Make**, **Power Automate** | Fast app-to-app workflows for beginners & business teams |
| **Low-Code** | Visual builder + small Python/JavaScript custom code | **n8n** (self-hostable!), **Google Apps Script** | Custom logic, strict data privacy, error retries, Sheets/Gmail/API control |

### 4. Worked Leave Request Automation & 4 Safety Safeguards (Slides 12–14)
* **Worked Flow:** `Trigger: Leave Form Submitted` -> `AI Extract & Classify (sick/casual/other -> JSON)` -> `Decision: JSON valid & dates in future?` (No -> retry once, then ask faculty) -> `Action: Log to Sheet + Email student` -> `Human: Faculty approves when type == 'other'`.
* **4 Automation Risks & Fixes (Slide 14):**
  1. **Wrong AI Output** -> *Fix:* Validate schema/values before executing downstream actions!
  2. **Data Privacy** -> *Fix:* Minimize fields sent out (strip unnecessary PII).
  3. **Runaway Loops (infinite triggers / API spam)** -> *Fix:* Set rate limits, max retries, and alerts.
  4. **No Owner** -> *Fix:* Assign an explicit human owner who receives failure notifications!
