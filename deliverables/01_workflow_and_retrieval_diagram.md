# Deliverable 1: Knowledge-Answer Workflow & Hybrid Retrieval Diagram

This deliverable maps **Case Study no. 149 (AI-Powered FAQ Knowledge Assistant)** onto the **4-Stage AI Workflow Model** (`Input -> AI Processing -> Validation -> Output`) and uses the standard **Flowchart Mapping Notation** (`Start/End`, `Process`, `Decision`, `Human Review`) taught in Unit 4 (`Understanding_AI_Workflows.pdf` and `AI_Workflow_Design.pdf`).

---

## 1. End-to-End 4-Stage Knowledge-Answer Workflow

```mermaid
flowchart TD
    %% Stage 1: Input & Triage
    Start([User Submits FAQ Question]) --> Triage["Stage 1 Process: Prompt 1 Query Triage & Safety Router"]
    Triage --> InjectCheck{"Decision: Prompt Injection or Adversarial?"}
    InjectCheck -- "Yes" --> EscSafety[/"Human / Trust & Safety Escalation + Log KB Gap"/]
    InjectCheck -- "No" --> AccountCheck{"Decision: Account-Specific Private Query?"}
    AccountCheck -- "Yes" --> EscAccount[/"Human / Authenticated Tier-2 Support + Log Gap"/]

    %% Stage 2: AI Processing (Hybrid RAG + Grounded Synthesis)
    AccountCheck -- "No: General FAQ" --> HybridRet["Stage 2 Process: Hybrid RAG Search (BM25 + TF-IDF Cosine + RRF Top-K=4)"]
    HybridRet --> ConfGate{"Decision: Top Confidence >= Min Similarity (0.14)?"}
    ConfGate -- "No" --> EscLow[/"Fallback: Insufficient Evidence + Log to kb_gaps_log.jsonl"/]
    ConfGate -- "Yes" --> OutdatedGate{"Decision: Top Chunk Marked status=outdated?"}
    OutdatedGate -- "Yes" --> EscOld[/"Human / Migration Support + Warn Deprecated Article"/]
    OutdatedGate -- "No" --> ConflictGate{"Decision: >=2 Articles in Same conflict_group?"}
    ConflictGate -- "Yes" --> EscConflict[/"Human / Policy Ops Escalation + Cite Both Sources"/]

    %% Stage 3: Synthesis & Claim Verification
    ConflictGate -- "No" --> Synth["Stage 2 Process: Prompt 2 Grounded Answer Synthesis with Citations"]
    Synth --> Verify["Stage 3 Validation: Claim-by-Claim Grounding & Citation Integrity Check"]
    Verify --> PassGate{"Decision: Grounding == 1.0 & Citations Valid?"}
    PassGate -- "No: Retry / Fail" --> EscLow

    %% Stage 4: Output
    PassGate -- "Yes" --> Out(["Stage 4 Output: Concise Verified Answer + Inline [KB-ID] URLs"])
```

---

## 2. Hybrid Retrieval (RAG) Sub-Pipeline Architecture

Why Hybrid Retrieval instead of pure keyword or pure vector search?
* **BM25 Sparse Search** excels on exact identifiers, error codes, header names, and version tags (`429`, `Retry-After`, `X-NovaCloud-Signature`, `HMAC-SHA256`, `NC-123`, `v1`, `XML`).
* **TF-IDF Normalized Cosine Vector Search** captures broader conceptual overlap across multi-word topics (`offline sync conflict resolution`, `annual cancellation refund window`).
* **Reciprocal Rank Fusion (RRF)** merges both ranked lists without scale bias using:
  $$\text{RRF}(d) = \frac{1}{60 + \text{rank}_{\text{BM25}}(d)} + \frac{1}{60 + \text{rank}_{\text{Vector}}(d)}$$

```mermaid
flowchart LR
    KB[("Approved Help-Centre Markdown Files KB-001..KB-009")] --> Parser["Parse Frontmatter (status, conflict_group, url)"]
    Parser --> Chunker["Section-Aware Sliding Window Chunker (120 words, 25 overlap)"]
    Chunker --> IndexBM25["Okapi BM25 Index (k1=1.5, b=0.75)"]
    Chunker --> IndexVec["L2-Normalized TF-IDF Cosine Vector Store"]

    Query([Normalized User Query]) --> Tok["Tokenize, Strip Stopwords & Normalize Suffixes"]
    Tok --> IndexBM25
    Tok --> IndexVec
    IndexBM25 --> RRF["Reciprocal Rank Fusion (k=60) + Confidence Calibration"]
    IndexVec --> RRF
    RRF --> TopK["Top-K=4 XML Grounding Context (<retrieved_passages>)"]
```

---

## 3. Stage-by-Stage Failure Prevention Matrix

| Stage | Potential Failure Mode | Safeguard Built Into Case Study #149 |
| :--- | :--- | :--- |
| **1. Input** | Prompt injection or private invoice query | `TriageResult` Pydantic gate blocks before retrieval |
| **2. Processing** | Context drift or invented policy | Strict `<retrieved_passages>` XML isolation + negative constraints |
| **3. Validation** | Outdated article, policy conflict, or hallucinated URL | Metadata conflict/outdated checks + `verify_draft()` claim audit |
| **4. Output** | Missing KB coverage goes unnoticed | `KnowledgeGapLogger` writes JSONL record to `outputs/kb_gaps_log.jsonl` |
