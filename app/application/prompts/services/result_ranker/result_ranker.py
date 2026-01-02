import math
import statistics

from domain.document_chunks.model.model import DocumentChunk
from infra.utils.cross_encoder import CrossEncoder


class ResultRanker:
    """
    Модуль для ранжировки списка релевантных документов с помощью 
    кросс-энкодера.
    """

    # Слоты для экономии памяти
    __slots__ = ("_cross_encoder")

    def __init__(
        self,
        cross_encoder: CrossEncoder,
    ) -> None:
        """
        Инициализация ранжировщика.

        Args:
            cross_encoder (CrossEncoder): Кросс-энкодер для оценки 
            релевантности документов по отношению к запросу.

        """
        # Энкодер для ранжирования результатов векторного поиска
        self._cross_encoder = cross_encoder

    def rank(
        self,
        document_chunks: list[DocumentChunk],
        query: str,
    ) -> None:
        """
        Рассчитывает оценки релевантности для каждого документа и
        присваивает их полю `ce_score` в DocumentChunk.

        Args:
            document_chunks (list[DocumentChunk]): Список чанков 
            документов для ранжирования.
            query (str): Текст поискового запроса.

        Returns:
            None: Оценки записываются напрямую в объекты DocumentChunk.

        """
        if document_chunks:
            # Получаем скоры по результатам векторного поиска
            scores: list[float] = self._cross_encoder.get_scores(
                document_chunks,
                query,
            )
            # Присваиваем документу финальную оценку
            for i, doc in enumerate(document_chunks):
                doc.ce_score = scores[i]

            # Вычисляем среднее и стандартное
            # отклонение для нормализации
            mean = statistics.mean(scores)
            std = statistics.stdev(scores) if len(scores) > 1 else 1.0

            # Нормализуем ce_score через Z-score и сигмоидную функцию
            # чтобы привести все значения к диапазону (0, 1)
            for i, doc in enumerate(document_chunks):
                if std == 0:
                    z: float = 0.0
                else:
                    z: float = (doc.ce_score - mean) / std
                doc.ce_score = 1 / (1 + math.exp(-z))
