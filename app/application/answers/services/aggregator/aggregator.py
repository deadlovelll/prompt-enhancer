from domain.text_document.model import TextDocument
from domain.vector_document.model import VectorDocument


class Aggregator:
    
    async def aggregate_results(
        self, 
        text_documents: list[TextDocument],
        vector_document: list[VectorDocument],
    ) -> None:
        
        return
