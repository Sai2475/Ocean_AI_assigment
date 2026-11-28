import math
import re
from typing import List, Dict, Any, Tuple
from collections import Counter
from forgeai.ingestion.chunker import Chunk
from forgeai.llm.schemas import RetrievalParams

class HybridRetriever:
    def __init__(self, chunks: List[Chunk]):
        self.chunks = chunks
        self.doc_count = len(chunks)
        self.chunk_tokens: List[List[str]] = []
        self.df: Counter = Counter()
        self.avg_dl: float = 0.0

        self._index()

    def _tokenize(self, text: str) -> List[str]:
        # Normalizes alphanumeric words, preserves part numbers like 'cyl-902'
        return [t.lower() for t in re.findall(r"[A-Za-z0-9_\-]+", text) if len(t) > 1]

    def _index(self):
        total_tokens = 0
        for chunk in self.chunks:
            tokens = self._tokenize(chunk.text)
            self.chunk_tokens.append(tokens)
            unique_terms = set(tokens)
            for term in unique_terms:
                self.df[term] += 1
            total_tokens += len(tokens)

        self.avg_dl = (total_tokens / self.doc_count) if self.doc_count > 0 else 1.0

    def _bm25_score(self, query_tokens: List[str], chunk_idx: int, k1: float = 1.5, b: float = 0.75) -> float:
        score = 0.0
        doc_tokens = self.chunk_tokens[chunk_idx]
        doc_len = len(doc_tokens)
        if doc_len == 0:
            return 0.0

        term_counts = Counter(doc_tokens)

        for q in query_tokens:
            if q not in term_counts:
                continue
            freq = term_counts[q]
            df_val = self.df.get(q, 0)
            idf = math.log(1.0 + (self.doc_count - df_val + 0.5) / (df_val + 0.5))
            denom = freq + k1 * (1.0 - b + b * (doc_len / self.avg_dl))
            score += idf * ((freq * (k1 + 1.0)) / denom)

        return score

    def retrieve(self, query: str, params: RetrievalParams) -> List[Tuple[Chunk, float]]:
        query_tokens = self._tokenize(query)
        if not query_tokens or not self.chunks:
            return []

        scored: List[Tuple[Chunk, float]] = []
        for i, chunk in enumerate(self.chunks):
            bm_score = self._bm25_score(query_tokens, i)
            # Add simple token overlap ratio bonus
            chunk_set = set(self.chunk_tokens[i])
            overlap_bonus = sum(1 for q in set(query_tokens) if q in chunk_set) / max(len(set(query_tokens)), 1)
            composite_score = bm_score + (overlap_bonus * 2.0)

            if composite_score >= params.similarity_threshold:
                scored.append((chunk, composite_score))

        # Sort descending by score
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:params.top_k]

    def format_context(self, retrieved: List[Tuple[Chunk, float]]) -> str:
        if not retrieved:
            return "No relevant documentation found."
        
        blocks = []
        for rank, (chunk, score) in enumerate(retrieved, start=1):
            blocks.append(
                f"--- SOURCE [{rank}]: {chunk.doc_name} (Page {chunk.page_num}) [Relevance: {score:.2f}] ---\n"
                f"{chunk.text}\n"
            )
        return "\n".join(blocks)
