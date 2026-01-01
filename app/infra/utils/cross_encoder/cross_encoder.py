import numpy as np
from sentence_transformers import CrossEncoder as LibCrossEncoder

from domain.document_chunks.model.model import DocumentChunk


class CrossEncoder:
    """
    Обёртка для модели CrossEncoder.

    Используется для оценки релевантности пары (query, document).

    Attributes:
        _model: экземпляр модели CrossEncoder.

    """

    # Слоты для экономии памяти
    __slots__ = ("_model")

    def __init__(
        self,
    ) -> None:
        """
        Инициализация CrossEncoder с предобученной моделью.

        После инициализации объект готов для вычисления оценок
        релевантности для списка документов.
        """
        # Инцииализация модели
        self._model = LibCrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

    def get_scores(
        self,
        vector_documents: list[DocumentChunk],
        query: str,
    ) -> list[float]:
        """
        Вычисляет релевантность каждого документа относительно запроса.

        Args:
            vector_documents (list[DocumentChunk]): список объектов 
            DocumentChunk, содержащих текст документа.
            query (str): поисковый запрос.

        Returns:
            list[float]: список оценок релевантности (float) для каждого
            документа.

        """
        # Получаем тексты полученной информации
        vec_texts: list[str] = [doc.text for doc in vector_documents]
        # Выполняем ранжирование результатов
        cross_scores: np.ndarray = self._model.predict(
            [[query, t] for t in vec_texts],
        )
        # Возвращаем результат в виде списка
        return cross_scores.tolist()
