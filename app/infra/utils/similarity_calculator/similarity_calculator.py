import numpy as np


class SimilarityCalculator:
    
    def calculate(self, embeddings: np.ndarray) -> np.ndarray:
        window = 3
        similarities: np.ndarray = np.array([
            np.dot(embeddings[i:i+window-1].mean(axis=0), 
            embeddings[i+1:i+window].mean(axis=0))
            for i in range(len(embeddings) - window + 1)
        ])
        return similarities