import numpy as np

from domain.vector_document.model import VectorDocument

from sentence_transformers import CrossEncoder as LibCrossEncoder


class CrossEncoder:
    
    __slots__ = ('_model')
    
    def __init__(
        self,
    ) -> None:
        
        self._model = LibCrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
        
    def get_scores(
        self, 
        vector_documents: list[VectorDocument],
        query: str,
    ) -> list[float]:
        
        vec_texts: list[str] = [doc.content for doc in vector_documents]
        cross_scores: np.ndarray = self._model.predict(
            [[query, t] for t in vec_texts]
        )
        return cross_scores.tolist()