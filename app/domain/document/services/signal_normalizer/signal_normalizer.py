import statistics
import math

from domain.document.model import DocumentChunk


class SignalNormalizer:

    def normalize(self, chunks: list[DocumentChunk]) -> None:
        bm25_vals = [
            c.bm25_score for c 
            in chunks if c.bm25_score 
            is not None
        ]
        vec_vals = [
            c.vec_similarity for c 
            in chunks if c.vec_similarity 
            is not None
        ]

        bm25_norm = self._zscore_sigmoid(bm25_vals) if bm25_vals else []
        vec_norm = self._zscore_sigmoid(vec_vals) if vec_vals else []

        i = j = 0
        for c in chunks:
            if c.bm25_score is not None:
                c.bm25_norm = bm25_norm[i]
                i += 1
            if c.vec_similarity is not None:
                c.vec_norm = vec_norm[j]
                j += 1
                
    def _zscore_sigmoid(self, values: list[float]) -> list[float]:
        mean = statistics.mean(values)
        std = statistics.stdev(values) if len(values) > 1 else 1.0

        result = []
        for v in values:
            z = (v - mean) / std
            result.append(1 / (1 + math.exp(-z)))
        return result