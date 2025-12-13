from domain.document.model.model import DocumentChunk
from infra.utils.cross_encoder import CrossEncoder


class ResultRanker:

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
        document_chunks: list[DocumentChunk],
        query: str,
    ) -> None:

        if document_chunks:
            # Получаем скоры по результатам векторного поиска
            scores: list[float] = self._cross_encoder.get_scores(
                document_chunks,
                query,
            )
            # Присваиваем документу финальную оценку
            for i, doc in enumerate(document_chunks):
                doc.ce_score = scores[i]
