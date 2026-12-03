# Study Guide 03 — Unit 3: AI for Research, Professional Productivity & AI-Assisted Coding

> **Course Coverage:** Syllabus Unit 3 (`Unit 3.png`) + Professor Study Notes:
> 1. `AI for Research & Academic Work - SA - Unit 3.pdf` (11 Slides)
> 2. `AI for Professional Productivity.pdf` (12 Pages — 10 Specialized Tools)
> 3. `AI-Assisted Coding.pdf` (10 Slides)

---

## Part A: AI for Research & Academic Work (Ethan Mollick's *Co-Intelligence*)

### 1. Treat AI Like a Smart Intern, Not Google Search (Slides 1–2)
Google Search hands you a list of links you have to read yourself. An LLM acts like an eager, super-fast **intelligent intern**: brilliant at drafting and summarizing, *but* prone to bluffing when unsure!

Ethan Mollick defines **two collaboration modes** plus **one non-negotiable rule**:

| Strategy | Analogy | How You Work Together | Best When |
| :--- | :--- | :--- | :--- |
| **The Centaur Strategy** | Half-human, half-horse — clear boundary line. | **Clear Division of Labor:** You decide *what* to research, delegate heavy reading/drafting to AI, and inspect/verify the final output. | Summarizing 50-page PDFs, extracting tables, building first drafts. |
| **The Cyborg Strategy** | Deep continuous fusion — working as one unit. | **Continuous Co-Creation:** Bounce ideas minute-by-minute, co-edit sentences line-by-line in real time. | Complex writing, brainstorming research angles, debugging code interactively. |
| **The Golden Rule** | Pilot & Autopilot. | **Always Human-in-the-Loop:** Never trust AI blindly. AI provides velocity; human expertise supplies judgment and verification. | **Every single task!** |

### 2. Three Core Academic Research Workflows (Slides 3–7)
1. **Literature Exploration ("Layman-to-Expert" using Perplexity AI):**
   * *Step 1:* Ask AI to explain a brand-new field using simple analogies (*"like I am a 1st-year engineering student"*) and highlight the top 3 active debates.
   * *Step 2:* Note technical terms/authors from citations, then ask for a structured reading list of 3 landmark papers.
2. **Smart Role-Based PDF Summarization (Claude / ChatGPT PDF Upload):**
   * Never type a lazy `"summarize this"`. Instead assign a **Role + Exact Extraction Checklist** (e.g., *"Act as a startup CFO. Extract ONLY: (1) monetary metrics, (2) top 3 operational risks, (3) 4-bullet executive summary. Ignore introductory filler."*).
3. **Multi-Paper Comparison Matrix (Consensus.app / Elicit.com):**
   * Ask a focused research question (e.g., *"Does remote work improve developer productivity?"*) and synthesize a structured comparison table across papers: `Paper Title | Sample Size / Methodology | Main Finding | Limitations`.

### 3. The Jagged Frontier & Anti-Hallucination Audit (Slides 8–11)
* **What is the Jagged Frontier?** Imagine a fortress wall with jagged peaks and valleys: AI can write a PhD-level literature critique effortlessly (a high peak), then fail basic citation counting or invent fake DOIs right next to it (a deep valley)! Never assume brilliance in Task A guarantees reliability in Task B.
* **The 4-Step Anti-Hallucination Citation Verification Audit (Task 4, Slide 9):**
  1. Generate citations/quotes with an LLM.
  2. Paste **every single paper title** into **Google Scholar** (`scholar.google.com`).
  3. Manually verify 3 facts: Does the paper exist? Do the authors match? Does the quote actually appear on that page?
  4. Write a **Human Audit Note** documenting any hallucinated reference you caught and replaced!
* **Ethan Mollick's 3 Golden Rules (Slide 11):**
  1. **Always Be Experimenting:** Test tools to discover where AI's jagged frontier sits today.
  2. **Be the Human in the Loop:** Human judgment remains the final quality gate.
  3. **Assume This Is the Worst AI Will Ever Be:** Master these workflows now — capabilities only accelerate.

---

## Part B: AI for Professional Productivity (10 Specialized Tools & New Formula)

> **Professor's Framing:** *"Students did not just generate content. They practised an end-to-end professional workflow: writing, analysing, presenting, documenting, improving prompts, checking facts, extracting insights, adapting for audiences, and auditing AI work."*

Why stop at general chatbots (ChatGPT/Claude/Gemini/Copilot/NotebookLM)? Professionals match **purpose-built specialized tools** to each job:

| # | Tool | Domain | Concrete Task | What It Does & Verification Step |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Grammarly** (`grammarly.com`) | Professional Writing | *Professional Email Fix* | Polishes grammar, clarity, tone, and readability; compare raw vs. polished email. |
| **2** | **Otter.ai** (`otter.ai`) | Meeting Intelligence | *Meeting Report* | Transcribes conversations and extracts summaries, highlights, and action items; check accuracy of names/decisions. |
| **3** | **Gamma** (`gamma.app`) | Presentation Design | *5-Slide Presentation* | Converts topics/documents into structured visual slide decks; refine story flow & verify claims. |
| **4** | **Scribe** (`scribe.com`) | SOP & Process Docs | *SOP Documentation* | Records step-by-step screen clicks into illustrated how-to guides and training manuals. |
| **5** | **Jasper** (`jasper.ai`) | Brand & Content | *LinkedIn Post* | Generates marketing copy matched to brand voice; adapt ideas for executive audiences. |
| **6** | **PromptPerfect** (`promptperfect.jina.ai`) | Prompt Optimization | *Prompt Upgrade Challenge* | Rewrites vague prompts into structured instructions; compare before/after output quality. |
| **7** | **Perplexity** (`perplexity.ai`) | Research & Fact-Check | *AI Fact-Checking Detective* | Answers with linked live sources; *must* open and check original sources! |
| **8** | **Julius AI** (`julius.ai`) | Business Analytics | *Data to Business Insights* | Analyzes spreadsheets, builds charts, runs statistical modeling from plain English; verify math calculations! |
| **9** | **Canva** (`canva.com`) | Multi-Format Design | *One Idea, Three Formats* | Adapts one core insight into social posts, infographics, and presentations. |
| **10** | **Zapier** (`zapier.com`) | Workflow Automation | *Responsible AI Audit Flow* | Connects apps (`Trigger -> AI -> Action`) and inserts **human approval steps** before publishing! *(Note: Zapier itself is an automation connector, not an AI ethics auditor.)* |

### How These 10 Tasks Transform Work & The New Productivity Formula (Pages 10–12)
* **5 Global Impacts:** (1) Give people time back from routine formatting, (2) Make specialist skills accessible, (3) Help small businesses compete without huge teams, (4) Accelerate idea sharing across formats, (5) Build a culture of responsible innovation.
* **The New Productivity Formula (3 Pillars):**
  $$\textbf{Human Expertise} \text{ (Purpose, context, creativity, judgment)} + \textbf{Specialised AI Tools} \text{ (Drafting, analysis, design, automation)} + \textbf{Verification \& Responsibility} \text{ (Accuracy, privacy, ethics, approval)}$$
* **Golden Takeaway:** *"Do not aim to become someone who can generate content using AI. Aim to become someone who can solve real problems with AI, recognise when its answers are wrong, and take responsibility for the final outcome."*

---

## Part C: AI-Assisted Coding (From Basics to Best Practices)

### 1. Safe Foundations for Coding with AI (Slides 2–3)
* **Partner, Not Authority:** AI speeds up drafting, debugging, explaining, and testing, but suggestions can be outdated, insecure, or broken. Always review and *execute* code before trusting it!
* **Give Useful Context:** Always specify **programming language, goal, expected inputs, expected outputs, and edge-case constraints** (e.g., *"Write a Python function checking `'@'` and returning `False` for empty strings"*).
* **Protect Data & Secrets (CRITICAL!):** **NEVER** paste API keys, passwords, customer PII, or private company source code into unapproved consumer chatbots (remember the Samsung ChatGPT leak!). Always anonymize examples first.

### 2. Core AI Coding Tasks (Slides 4–6)
1. **Generate Code in Small Steps:** Ask for one single-purpose function at a time rather than an entire app at once. Refine iteratively!
   ```python
   # Example from Slide 4:
   def validate_email(email: str) -> bool:
       if not email:
           return False
       return "@" in email
   ```
2. **Debug Errors Effectively:** Give AI **4 pieces of evidence**: (1) exact minimal code snippet, (2) full traceback/error message, (3) expected behavior, (4) actual behavior. Ask for the **root cause** and minimal patch, then re-test adjacent code!
3. **Explain & Document Code:** Ask for plain-English walkthroughs of unfamiliar functions (`inputs -> logic -> outputs`) and generate docstrings/README setup guides — then verify every parameter name matches live code.

### 3. Quality, Testing & Repeatable Engineering Workflow (Slides 7–10)
* **Strengthen Software Tests:** Ask AI for **normal cases**, **edge cases** (empty strings, zero denominators), and **invalid inputs**. Run tests in your framework (`pytest`/`unittest`), inspect real coverage, and manually add domain edge cases!
* **Mandatory Code & Security Review:**
  * Check **correctness & readability** (avoid overly clever unreadable one-liners).
  * Audit **security & dependencies** (SQL/prompt injection risks, hardcoded secrets, and **phantom/hallucinated PyPI packages** — always verify unknown packages on official PyPI before `pip install`!).
* **The 3-Step Repeatable Coding Workflow (Slide 9):**
  1. **Draft & Explore (Human in Control):** AI proposes options; you make architectural decisions.
  2. **Small Steps (Version Control):** Review incremental diffs and commit frequently with **Git**.
  3. **Peer Review (Team Validation):** Have teammates review security-sensitive or high-impact changes.

---

## Exam Practice Questions (Unit 3)

1. **Q: Differentiate between the Centaur Strategy and the Cyborg Strategy with an example.**
   * **Model Answer:** In the *Centaur* strategy, humans and AI split tasks cleanly along a boundary (e.g., you choose the research scope, AI summarizes 50 PDFs, you fact-check the result). In the *Cyborg* strategy, human and AI collaborate continuously line-by-line (e.g., co-editing code or refining arguments minute by minute). Both obey the Golden Rule: Human-in-the-Loop.
2. **Q: Why must developers verify AI-suggested package names and never paste proprietary code into public AI tools?**
   * **Model Answer:** LLMs can hallucinate non-existent package names (which attackers sometimes exploit via *slopsquatting* malware), or suggest unsafe input handling. Meanwhile, pasting private source code, credentials, or PII into public tools risks permanent data leakage outside the organization.
3. **Q: State the 3 pillars of "The New Productivity Formula" from the professor's notes.**
   * **Model Answer:** (1) Human Expertise (purpose, context, judgment), (2) Specialised AI Tools (drafting, analysis, design, automation), and (3) Verification & Responsibility (accuracy, privacy, ethics, human approval).
