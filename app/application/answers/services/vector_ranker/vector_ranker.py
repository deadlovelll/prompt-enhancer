from app.domain.document.model.model import Document
from infra.utils.cross_encoder import CrossEncoder


class VectorRanker:
    
    # Слоты для экономии памяти
    __slots__ = ("_cross_encoder")
    
    def __init__(
        self,
        cross_encoder: CrossEncoder,
    ) -> None:
        
        # Энкодер для ранжирования результатов векторного поиска
        self._cross_encoder = cross_encoder
    
    def rank(
        self, 
        vector_documents: list[Document],
        query: str,
    ) -> None:
        
        if vector_documents:
            # Получаем скоры по результатам векторного поиска
            scores: list[float] = self._cross_encoder.get_scores(
                vector_documents,
                query,
            )
            # Присваиваем документу скор векторного поиска
            for i, doc in enumerate(vector_documents):
                doc.vector_score = scores[i]