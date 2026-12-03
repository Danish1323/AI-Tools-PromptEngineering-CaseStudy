"""Hybrid RAG Retriever combining BM25 lexical search, TF-IDF cosine vectors, and RRF."""

from collections import Counter
import math
import re
from typing import Dict, List, Sequence, Set, Tuple

from faq_assistant.models import Chunk, RetrievedChunk

STOPWORDS: Set[str] = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "for", "from", "how", "i", "if", "in", "is", "it", "me", "my", "of",
    "on", "or", "our", "the", "this", "to", "use", "we", "what", "when",
    "where", "which", "who", "why", "with", "you", "your",
}


def tokenize(text: str) -> List[str]:
    """Lowercase, extract alphanumeric/hyphen tokens, remove stopwords, and lightly normalize."""
    raw_tokens = re.findall(r"[a-z0-9][a-z0-9\-_.]*[a-z0-9]|[a-z0-9]", text.lower())
    tokens: List[str] = []
    for tok in raw_tokens:
        clean = tok.strip(".-_")
        if not clean or clean in STOPWORDS:
            continue
        # Lightweight plural/suffix normalization for consistent lexical matching
        if len(clean) > 4 and clean.endswith("ies"):
            clean = clean[:-3] + "y"
        elif len(clean) > 4 and clean.endswith("ing"):
            clean = clean[:-3]
        elif len(clean) > 3 and clean.endswith("s") and not clean.endswith("ss"):
            clean = clean[:-1]
        tokens.append(clean)
    return tokens


class HybridRetriever:
    """Indexes KB chunks and performs hybrid BM25 + TF-IDF Cosine + RRF retrieval."""

    def __init__(self, chunks: Sequence[Chunk], k1: float = 1.5, b: float = 0.75) -> None:
        self.chunks: List[Chunk] = list(chunks)
        self.k1 = k1
        self.b = b
        self.num_docs = len(self.chunks)

        # Precompute tokenized chunks and term frequencies
        self.doc_tokens: List[List[str]] = [tokenize(c.text) for c in self.chunks]
        self.doc_tf: List[Counter[str]] = [Counter(toks) for toks in self.doc_tokens]
        self.doc_lengths: List[int] = [len(toks) for toks in self.doc_tokens]
        self.avg_dl: float = (
            sum(self.doc_lengths) / self.num_docs if self.num_docs > 0 else 1.0
        )

        # Document frequency across all chunks
        self.df: Counter[str] = Counter()
        for tf in self.doc_tf:
            for term in tf.keys():
                self.df[term] += 1

        # Precompute L2-normalized TF-IDF vectors for dense-style cosine similarity
        self.idf_tfidf: Dict[str, float] = {
            term: math.log((1.0 + self.num_docs) / (1.0 + freq)) + 1.0
            for term, freq in self.df.items()
        }
        self.tfidf_vectors: List[Dict[str, float]] = []
        for tf in self.doc_tf:
            vec: Dict[str, float] = {}
            for term, count in tf.items():
                vec[term] = (1.0 + math.log(count)) * self.idf_tfidf.get(term, 1.0)
            norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
            self.tfidf_vectors.append({t: v / norm for t, v in vec.items()})

    def _bm25_scores(self, query_tokens: List[str]) -> List[float]:
        """Compute Okapi BM25 relevance score for each chunk."""
        scores = [0.0] * self.num_docs
        if not query_tokens or self.num_docs == 0:
            return scores

        unique_q = set(query_tokens)
        for idx, tf in enumerate(self.doc_tf):
            dl = self.doc_lengths[idx] or 1
            score = 0.0
            for term in unique_q:
                freq = tf.get(term, 0)
                if freq == 0:
                    continue
                df_t = self.df.get(term, 0)
                idf = math.log((self.num_docs - df_t + 0.5) / (df_t + 0.5) + 1.0)
                denom = freq + self.k1 * (1.0 - self.b + self.b * (dl / self.avg_dl))
                score += idf * ((freq * (self.k1 + 1.0)) / denom)
            scores[idx] = score
        return scores

    def _vector_cosine_scores(self, query_tokens: List[str]) -> List[float]:
        """Compute cosine similarity between normalized query TF-IDF vector and each chunk."""
        scores = [0.0] * self.num_docs
        if not query_tokens or self.num_docs == 0:
            return scores

        q_counts = Counter(query_tokens)
        q_vec: Dict[str, float] = {}
        for term, count in q_counts.items():
            if term in self.idf_tfidf:
                q_vec[term] = (1.0 + math.log(count)) * self.idf_tfidf[term]
        q_norm = math.sqrt(sum(v * v for v in q_vec.values()))
        if q_norm == 0.0:
            return scores
        q_vec = {t: v / q_norm for t, v in q_vec.items()}

        for idx, doc_vec in enumerate(self.tfidf_vectors):
            dot = sum(weight * doc_vec.get(term, 0.0) for term, weight in q_vec.items())
            scores[idx] = dot
        return scores

    def search(self, query: str, top_k: int = 4) -> List[RetrievedChunk]:
        """Retrieve top-k chunks fused with Reciprocal Rank Fusion (RRF) and normalized confidence."""
        q_tokens = tokenize(query)
        if not q_tokens or self.num_docs == 0:
            return []

        bm25 = self._bm25_scores(q_tokens)
        vec = self._vector_cosine_scores(q_tokens)

        bm25_ranks = self._ranks_from_scores(bm25)
        vec_ranks = self._ranks_from_scores(vec)

        q_set = set(q_tokens)
        results: List[RetrievedChunk] = []
        rrf_k = 60.0

        for idx, chunk in enumerate(self.chunks):
            # Ignore completely non-matching chunks
            if bm25[idx] <= 0.0 and vec[idx] <= 0.0:
                continue

            rrf = (1.0 / (rrf_k + bm25_ranks[idx])) + (1.0 / (rrf_k + vec_ranks[idx]))
            overlap_ratio = len(q_set & set(self.doc_tokens[idx])) / max(1, len(q_set))

            # Calibrated confidence blends cosine similarity, query coverage, and normalized BM25
            bm25_norm = min(1.0, bm25[idx] / 12.0)
            combined_confidence = round(
                min(1.0, 0.50 * vec[idx] + 0.30 * overlap_ratio + 0.20 * bm25_norm),
                4,
            )

            results.append(
                RetrievedChunk(
                    chunk=chunk,
                    bm25_score=round(bm25[idx], 4),
                    vector_score=round(vec[idx], 4),
                    rrf_score=round(rrf, 6),
                    combined_confidence=combined_confidence,
                )
            )

        results.sort(key=lambda r: (r.rrf_score, r.combined_confidence), reverse=True)
        return results[:top_k]

    @staticmethod
    def _ranks_from_scores(scores: List[float]) -> Dict[int, int]:
        """Convert raw scores into 1-based rank positions (1 = highest score)."""
        ordered: List[Tuple[int, float]] = sorted(
            enumerate(scores), key=lambda pair: pair[1], reverse=True
        )
        return {idx: rank + 1 for rank, (idx, _) in enumerate(ordered)}
