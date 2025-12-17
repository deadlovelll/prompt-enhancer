import numpy as np


class SentenceSegmenter:
    
    def segment(
        self, 
        sentences: list[str],
        similarities: np.ndarray,
    ) -> list[str]:
        
        threshold: float = 0.6
        chunk_boundaries: np.ndarray = np.where(
            similarities < threshold
        )[0] + 1

        chunks: list[str] = []
        start: int = 0
        for b in chunk_boundaries:
            chunks.append(" ".join(sentences[start:b]))
            start = b
        chunks.append(" ".join(sentences[start:]))
        
        return chunks