import numpy as np
from sentence_transformers import CrossEncoder as LibCrossEncoder

from domain.vector_document.model import VectorDocument


class CrossEncoder:

    # Слоты для экономии памяти
    __slots__ = ('_model')

    def __init__(
        self,
    ) -> None:

        # Инцииализация модели
        self._model = LibCrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

    def get_scores(
        self,
        vector_documents: list[VectorDocument],
        query: str,
    ) -> list[float]:

        # Получаем тексты полученной информации
        vec_texts: list[str] = [doc.content for doc in vector_documents]
        # Выполняем ранжирование результатов
        cross_scores: np.ndarray = self._model.predict(
            [[query, t] for t in vec_texts],
        )
        # Возвращаем результат в виде списка
        return cross_scores.tolist()
