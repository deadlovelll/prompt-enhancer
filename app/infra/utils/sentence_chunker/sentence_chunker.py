import hnswlib
import numpy as np


class SentenceChunker:
    
    def chunk(self, embeddings: np.ndarray) -> np.ndarray:
        num_elements, d = embeddings.shape
        index = hnswlib.Index(space='cosine', dim=d)
        index.init_index(max_elements=num_elements, ef_construction=200, M=16)
        index.add_items(embeddings)
        index.set_ef(50)  
        labels, distances = index.knn_query(embeddings, k=2)
        similarities = 1 - distances[:, 1]  
        return similarities