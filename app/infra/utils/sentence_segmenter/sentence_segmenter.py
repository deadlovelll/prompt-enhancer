import numpy as np


class SentenceSegmenter:
    
    MIN_SENTENCES = 8
    MIN_CHARS = 300
    
    def segment(
        self, 
        sentences: list[str],
        similarities: np.ndarray,
    ) -> list[str]:
        
        threshold = max(
            np.quantile(similarities, 0.15),
            similarities.mean() - 0.2 * similarities.std()
        )

        chunks: list[str] = []
        start: int = 0
        current_len: int = 0
        for i, sim in enumerate(similarities):
            current_len += len(sentences[i])

            if (
                sim < threshold
                and i + 1 - start >= self.MIN_SENTENCES
                and current_len >= self.MIN_CHARS
            ):
                chunks.append(" ".join(sentences[start:i+1]))
                start = i + 1
                current_len = 0

        chunks.append(" ".join(sentences[start:]))
        return chunks