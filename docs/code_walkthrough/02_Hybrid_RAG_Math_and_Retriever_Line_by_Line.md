# Walkthrough 02 — Hybrid RAG Math & `retriever.py` Line by Line

> **Analogy First:** Imagine an open-book exam where the textbook has 500 pages and you only have 10 seconds to find the right paragraph before answering.
> * **Keyword Search (BM25)** is like scanning the **Index** at the back of the book for exact technical words like `"429"` or `"HMAC-SHA256"`.
> * **Vector Search (TF-IDF Cosine)** is like comparing the **overall topic fingerprint** of your question against every paragraph's topic fingerprint.
> * **Reciprocal Rank Fusion (RRF)** is like combining votes from **two independent judges** (Judge BM25 + Judge Vector) to pick the single best passages!

---

## Part 1: Understanding the 3 Algorithms Before Reading the Code

### 1.1 Okapi BM25 (Sparse Lexical Search)
Plain word counting has a flaw: if a 500-word page mentions `"API"` 20 times and a 20-word page mentions `"API"` 3 times, the short page is probably more focused! Also, rare words like `"HMAC-SHA256"` matter 100x more than common words like `"plan"`.
BM25 solves both via:
* **IDF (Inverse Document Frequency):** Rewards rare terms that appear in few chunks.
* **TF Saturation (`k1=1.5`):** Seeing `"API"` 3 times helps, seeing it 50 times doesn't boost the score 50x (diminishing returns!).
* **Length Normalization (`b=0.75`):** Penalizes overly verbose chunks relative to average chunk length (`avg_dl`).

### 1.2 TF-IDF Cosine Vector Similarity
Turns every chunk and every query into a mathematical arrow (vector) in multi-dimensional word-space, scaled to length `1.0` (**L2 normalization**). Measuring the **dot product** between the query arrow and chunk arrow equals $\cos(\theta)$ — `1.0` if they point in the exact same topical direction, `0.0` if they share zero terms!

### 1.3 Reciprocal Rank Fusion (RRF)
BM25 scores might range `0..18`, while Cosine scores range `0..1`. Adding raw numbers directly lets BM25 dominate unfairly! RRF ignores raw scale and uses **ranks**:
$$\text{RRF}(d) = \frac{1}{60 + \text{rank}_{\text{BM25}}(d)} + \frac{1}{60 + \text{rank}_{\text{Vector}}(d)}$$
A chunk ranked #1 by both judges scores $\frac{1}{61} + \frac{1}{61} = 0.03278$, beating a chunk ranked #1 by one judge and #20 by the other!

---

## Part 2: Line-by-Line Walkthrough of `src/faq_assistant/retriever.py`

### Lines 1–17: Imports & `STOPWORDS`
* `from collections import Counter`: A special Python dictionary built to count items automatically (`Counter(["a", "b", "a"])` -> `{"a": 2, "b": 1}`).
* `import math`: Gives us `math.log` (logarithm) and `math.sqrt` (square root).
* `STOPWORDS`: A `Set[str]` (ultra-fast lookup bag) of glue words (`"a"`, `"the"`, `"how"`, `"is"`, `"in"`) that carry zero search meaning. Notice `"not"`, `"no"`, `"only"` are intentionally **excluded** from stopwords? Actually keeping `"no"`/`"not"` out of stopwords protects negations!

### Lines 20–36: `tokenize(text: str) -> List[str]`
1. **Line 22 (`re.findall(r"[a-z0-9][a-z0-9\-_.]*[a-z0-9]|[a-z0-9]", text.lower())`):**
   * Converts text to lowercase (`"API"` == `"api"`).
   * Regex keeps hyphenated & dotted technical tokens intact (`"hmac-sha256"`, `"x-novacloud-signature"`, `"v4.2"`, `"kb-003"`, `"2fa"`) instead of chopping them apart!
2. **Lines 24–27:** Strips leading/trailing punctuation (`.-_`) and skips stopwords.
3. **Lines 28–34 (Lightweight Suffix Stemming):**
   * `"policies"` -> `"policy"` (`endswith("ies")`)
   * `"billing"` -> `"bill"` (`endswith("ing")`)
   * `"webhooks"` -> `"webhook"` (`endswith("s")` unless it ends with `"ss"` like `"access"` or `"business"`!)
   * **Pro insight:** Why check `not clean.endswith("ss")`? Without that guard, `"access"` would turn into `"acces"` and `"business"` into `"busines"`!

### Lines 39–75: `HybridRetriever.__init__()` (Indexing Phase)
When you instantiate `HybridRetriever(chunks)`:
1. **Lines 42–46:** Saves `self.chunks`, BM25 hyperparameters `k1=1.5`, `b=0.75`, and `self.num_docs`.
2. **Lines 48–54:** Pre-tokenizes every chunk ONCE at startup (`self.doc_tokens`), builds word-count tables (`self.doc_tf`), records word counts (`self.doc_lengths`), and calculates average length `self.avg_dl`.
3. **Lines 56–60:** Builds `self.df` (**Document Frequency**): how many distinct chunks contain each word.
4. **Lines 62–75 (Building Normalized TF-IDF Vectors):**
   * **Line 63:** Smooth IDF formula: $\log\left(\frac{1 + N}{1 + \text{df}(t)}\right) + 1.0$.
   * **Line 69:** Sublinear TF scaling: $(1 + \log(\text{count})) \times \text{IDF}(t)$.
   * **Lines 70–71:** Computes Euclidean norm $\sqrt{\sum v^2}$ and divides every coordinate by `norm` so every vector has exact length `1.0`.

### Lines 77–97: `_bm25_scores(self, query_tokens)`
* Loops over every chunk index `idx` and every unique query token `term`.
* Skips terms absent from chunk (`if freq == 0: continue`).
* Computes BM25 IDF (`math.log((N - df + 0.5) / (df + 0.5) + 1.0)`) and length-normalized term weight, summing into `scores[idx]`.

### Lines 99–119: `_vector_cosine_scores(self, query_tokens)`
* Converts the query into a normalized TF-IDF vector `q_vec` using the precomputed `self.idf_tfidf` dictionary.
* If `q_norm == 0.0` (meaning NONE of the query's words exist anywhere in the Knowledge Base!), immediately returns all zeros — fast early exit!
* **Line 117 (`dot = sum(weight * doc_vec.get(term, 0.0) for term, weight in q_vec.items())`):** Because both `q_vec` and `doc_vec` already have unit length `1.0`, the dot product IS the exact Cosine Similarity! Notice we only loop over terms present in `q_vec` (sparse dictionary multiplication — super fast!).

### Lines 121–157: `search(self, query: str, top_k: int = 4)`
1. **Lines 123–125:** Tokenizes query; returns `[]` if empty.
2. **Lines 127–131:** Runs BOTH `_bm25_scores` and `_vector_cosine_scores`, then converts both lists into 1-based rank maps via `_ranks_from_scores`.
3. **Lines 136–155:** Loops through each chunk:
   * **Line 138:** If BOTH BM25 and Cosine are `0.0`, skips completely irrelevant chunks.
   * **Line 141:** Computes RRF score with `rrf_k = 60.0`.
   * **Line 142:** Computes `overlap_ratio` (what fraction of unique query tokens appeared in this chunk).
   * **Lines 145–149:** Computes calibrated `combined_confidence` ($0.50 \times \text{cosine} + 0.30 \times \text{overlap} + 0.20 \times \min(1.0, \text{BM25}/12.0)$) bounded in `[0.0, 1.0]`. Why calibrate a confidence score alongside RRF? Because RRF only tells you **relative rank** (which chunk is #1), NOT **absolute confidence** (whether the #1 chunk is actually relevant or just the best of a bad bunch!).
4. **Lines 156–157:** Sorts descending by `(rrf_score, combined_confidence)` and returns `results[:top_k]`.

### Lines 159–165: `_ranks_from_scores(scores)`
* `@staticmethod` means this helper doesn't need `self` — it just sorts `(index, score)` pairs from highest to lowest and returns `{original_chunk_index: rank}` starting at rank `1`.
