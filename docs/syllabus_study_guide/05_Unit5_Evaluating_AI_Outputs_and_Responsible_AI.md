# Study Guide 05 — Unit 5: Evaluating AI Outputs & Responsible AI

> **Course Coverage:** Syllabus Unit 5 (`Unit 5.png`) + Professor Study Notes:
> 1. `Evaluating_AI_Outputs.pdf` (17 Slides)
> 2. `Responsible_AI_Lecture.pdf` (24 Slides)

---

## Part A: Evaluating AI Outputs (Hallucinations, Verification & Fact-Checking)

### 1. The Big Idea: Fluent Is NOT Correct (Slide 3)
An LLM writes with textbook grammar and authoritative confidence whether it is **100% right** or **100% making things up**!
* **Sounds Right (Illusion):** Confident tone, polished structure, reads like an expert, tempting to copy-paste unchecked.
* **Is Right (Reality):** Facts match primary sources, numbers add up, citations actually exist, step-by-step logic holds.

### 2. Why LLMs Hallucinate & What Hallucinations Look Like (Slides 4–6)
**4 Root Causes of Hallucinations:**
1. **Pattern Prediction:** Generates statistically *likely* sequences of words, not verified truth.
2. **Training Gaps:** Missing, rare, or post-cutoff knowledge.
3. **Pressure to Answer:** Vague or leading prompts force the model to guess rather than say `"I don't know"`.
4. **No Source Check:** Without RAG or external tools, an LLM cannot verify claims against live documents.

**4 Classic Hallucination Types (Memorize + Class Activity Answers!):**
| Type | Definition | Concrete Example (Slide 6 Activity!) |
| :--- | :--- | :--- |
| **Fabricated Facts** | Invented names, statistics, or events | *"A 2019 paper by R. Mehra proved microfinance doubled rural incomes in every Indian state."* (Suspiciously sweeping claim + unverifiable source!) |
| **Fake Citations** | Real-looking DOIs, paper titles, or URLs that 404 | Inventing a fake journal volume or URL |
| **Faulty Reasoning** | Confident arithmetic or logic errors | Mis-adding percentages in a multi-step summary |
| **Outdated Claims** | Old facts presented as current truth | *"The newest Python release is version 3.6"* (Outdated! Today Python is 3.14) |

*(Meanwhile, `"Python lists are mutable, while tuples are immutable"` is Verified/Accurate!)*

### 3. The 4 Quality Dimensions & Reliability Factors (Slides 7–8)
| Dimension | Core Question | Example |
| :--- | :--- | :--- |
| **Accuracy** | *Is this answer right?* | Numbers in summary table match source spreadsheet |
| **Reliability** | *Is it right consistently every time?* | Running the same prompt 10 times yields consistent facts |
| **Completeness** | *Is anything missing?* | All 5 requested sections covered without skipping edge cases |
| **Relevance** | *Does it actually answer what was asked?* | Matches the user's question & target audience (not tangential trivia!) |

**4 Things That Affect Reliability:** Prompt clarity, Task type (creative vs factual), Source context (RAG/supplied docs cut guessing dramatically!), and Randomness (temperature sampling).

### 4. Risk-Based Checking & Claim-by-Claim Verification (Slides 9–14)

#### Risk-Based Checking Matrix (Slide 9)
* **Low Risk** (brainstorming, email polish) -> Quick read.
* **Medium Risk** (study summaries, code snippets) -> Check key facts; **run the code!**
* **High Risk** (medical, legal, financial, customer policy, grades) -> **Primary sources + expert human review!**

#### The 4-Step Verification Process (Slide 10 — *"Verify claims, not paragraphs"*)
1. **Break Down:** Split an entire paragraph into single atomic claims (names, dates, percentages, policy rules).
2. **Find Sources:** Locate official, primary, or peer-reviewed documents.
3. **Cross-Check:** Compare against two independent credible sources.
4. **Decide & Record:** Accept, correct, or reject — and **log the source evidence** for repeatability!

#### 4 Fact-Checking Techniques & The Source Trust Ladder (Slides 11–12)
* **4 Techniques:** (1) **Ask for Evidence** (require exact supporting line quotes, then open them), (2) **Read Laterally** (open new tabs to check independent sites rather than trusting one page), (3) **Recalculate** (redo AI math/totals independently in Excel/Python!), (4) **Cross-Model Check** (compare ChatGPT vs Claude/Gemini — disagreement signals "investigate!").
* **Source Trust Ladder:** `Primary / Official Docs (High)` > `Peer-Reviewed Journals / Textbooks (High)` > `Reputable Media (Medium)` > `Blogs / Forums / Social (Low — leads only)` > `Unverified AI Answers (Unverified — always verify!)`.

#### Prompts That Make Checking Easy (Slide 13 — Used Directly in Case Study #149!)
```text
// ASK FOR EVIDENCE:   Answer ONLY from the text below. Quote the line that supports each point.
// ALLOW UNCERTAINTY:  If you are not sure, say "I don't know". Do not guess.
// ASK FOR CONFIDENCE: Rate each claim High / Medium / Low and say why.
```

---

## Part B: Responsible AI (Bias, Privacy, Copyright, Ethics & Human Oversight)

> **Definition:** *Responsible AI means developing and using AI in a fair, ethical, transparent, secure, and accountable way.*

### The 5 Pillars of Responsible AI (Slide 4)
1. **Bias & Fairness** — Is AI treating people fairly?
2. **Privacy** — Is AI protecting personal & confidential data?
3. **Copyright** — Is AI respecting intellectual property?
4. **Ethics** — Is AI being used responsibly without harm?
5. **Human Oversight** — Are humans staying in meaningful control?

### Pillar 1: Bias & Fairness (Slides 5–9)
* **How Bias Enters AI:** `Biased Historical Data` -> `Biased Pattern Learning` -> `Unfair Predictions`. AI optimizes historical correlation, NOT justice!
* **Real Case — Amazon's Recruitment AI (2018):** Trained on 10 years of mostly male engineering resumes; the model penalized resumes containing `"women's"` (e.g., *women's chess club*) and was scrapped.
* **Why "Just Delete the Gender Column" Fails (Proxy Variables, Slide 8):** AI infers sensitive attributes from **indirect proxies**: *Job history*, *College*, *Clubs/Activities*, and *Career gaps*!
* **4-Step Fair AI Design Lifecycle:** `1. Diverse Data` -> `2. Group Testing` -> `3. Fairness Audits` -> `4. Human Review`.

### Pillar 2: Privacy (Slides 10–14)
* **6 Sensitive Data Categories:** Personal info, Medical records, Financial data, Photos & voice, Location, **Code & chats**.
* **Real Case — Samsung & ChatGPT (2023):** Engineers pasted proprietary chip source code & internal meeting notes into ChatGPT to save 20 minutes; Samsung restricted external GenAI usage after the data exposure incident!
* **5 Privacy Risks:** Data leakage, Unauthorised collection, Surveillance (facial tracking), **Re-identification** (linking "anonymized" data back to real people), Sensitive data exposure (passwords/API keys).
* **4 Practical Protections:** **Data Minimisation** (send only what's strictly needed), **Encryption** (in transit & at rest), **Anonymisation** (strip PII), **Access Control** (RBAC / least privilege). *(Advanced: differential privacy & federated learning).*

### Pillar 3: Copyright & Intellectual Property (Slides 15–16)
* Two central legal questions: (1) Can copyrighted material train AI without permission? (2) Can AI outputs reproduce protected works? *(Laws vary by jurisdiction.)*
* **2 Landmark Cases:**
  * **GitHub Copilot:** Trained on public GitHub code -> raised licensing/attribution issues. **Key exam insight: Public code is NOT automatically copyright-free!** Open-source licenses (GPL, MIT, Apache) carry binding rules.
  * **Getty Images vs. Stability AI (2023):** Lawsuit alleging unauthorized scraping of stock images for commercial image generation training.

### Pillar 4: Ethics — 6 Core Principles (Slides 17–18)
*"Can AI be technically accurate yet ethically wrong?" YES!*
1. **Beneficence:** Do positive good for people.
2. **Non-maleficence:** Avoid causing harm.
3. **Autonomy:** Preserve human agency and choice.
4. **Justice:** Distribute benefits & burdens equitably.
5. **Accountability:** Ensure an identifiable human/org owns failures.
6. **Transparency:** Disclose AI involvement clearly.
* **Real Case — Social Media Algorithms:** Optimizing purely for clicks/watch-time creates echo chambers/filter bubbles and amplifies outrage; Responsible AI balances engagement with user well-being.

### Pillar 5: Three Levels of Human Oversight (Slides 19–22)
$$\textbf{AI Recommendation} + \textbf{Human Judgment} = \textbf{Responsible Decision-Making}$$

| Level | Meaning | Real-World Example |
| :--- | :--- | :--- |
| **Human-in-the-Loop (HITL)** | Human explicitly approves *before* final action executes. | Doctor confirms an AI radiology scan diagnosis; support agent approves an escalated billing reply. |
| **Human-on-the-Loop (HOTL)** | AI runs autonomously; humans monitor live dashboards and intervene on anomalies. | Cybersecurity SOC analyst watching automated AI threat alerts. |
| **Human-in-Command (HIC)** | Leadership holds overall strategic authority over where AI is allowed at all. | University or bank banning unreviewed AI grading/loan rejections. |

### Integrative Exam Case Study: AI Student Monitoring System (Slides 21–22)
A college builds an AI system with facial recognition attendance, failure prediction, and automated disciplinary action:
1. Face recognition misidentifies minority students -> **Bias & Fairness**
2. Student photos stored indefinitely without safeguards -> **Privacy**
3. Study materials copied from paid copyrighted textbooks -> **Copyright**
4. Students punished automatically based on predictions -> **Ethics (Non-maleficence & Justice)**
5. Faculty blindly trusts AI without checking -> **Lack of Human Oversight**

### Closing Mindset — 3 Questions Every Responsible Engineer Asks (Slide 24)
1. **Can we build it?** *(Technical feasibility is only Step 1)*
2. **Could it harm people?** *(Bias, privacy, IP, misuse)*
3. **Who is responsible?** *(Clear human accountability)*
