from domain.text_document.model import TextDocument
from domain.vector_document.model import VectorDocument

from infra.utils.cross_encoder import CrossEncoder


class Aggregator:
    
    __slots__ = ('_cross_encoder')
    
    def __init__(
        self,
        cross_encoder: CrossEncoder,
    ) -> None:
        
        self._cross_encoder = cross_encoder
    
    async def aggregate_results(
        self, 
        text_documents: list[TextDocument],
        vector_documents: list[VectorDocument],
        query: str,
    ) -> None:
        
        scores: list[float] = self._cross_encoder.get_scores(
            vector_documents, 
            query,
        )
        for i, doc in enumerate(vector_documents):
            doc.score = scores[i]
            
        
