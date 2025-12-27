import math
import statistics

from domain.document_chunk.model import DocumentChunk


class SignalNormalizer:
    """
    Нормализует сигналы BM25 и векторного сходства (vec_similarity) для 
    DocumentChunk с помощью Z-score и сигмоидной функции. Результаты 
    сохраняются в полях `bm25_norm` и `vec_norm` объектов DocumentChunk.
    """

    def normalize(
        self,
        chunks: list[DocumentChunk],
    ) -> None:
        """
        Выполняет нормализацию BM25 и векторного сходства для списка 
        DocumentChunk.

        Args:
            chunks (list[DocumentChunk]): Список объектов DocumentChunk, 
            которые нужно нормализовать.

        """
        # Составляем списки значений для нормализации
        bm25_vals: list[float] = [
            c.bm25_score for c
            in chunks if c.bm25_score
            is not None
        ]
        vec_vals: list[float] = [
            c.vec_similarity for c
            in chunks if c.vec_similarity
            is not None
        ]

        # Применяем Z-score и сигмоиду к каждому сигналу
        bm25_norm: list[float] = (
            self._zscore_sigmoid(bm25_vals)
            if bm25_vals else []
        )
        vec_norm: list[float] = (
            self._zscore_sigmoid(vec_vals)
            if vec_vals else []
        )

        # Распределяем нормализованные значения обратно в объекты
        i: int = 0
        j: int = 0
        for c in chunks:
            if c.bm25_score is not None:
                c.bm25_norm = bm25_norm[i]
                i += 1
            if c.vec_similarity is not None:
                c.vec_norm = vec_norm[j]
                j += 1

    def _zscore_sigmoid(
        self,
        values: list[float],
    ) -> list[float]:
        """
        Применяет нормализацию Z-score и сигмоидную функцию к списку 
        чисел.

        Args:
            values (list[float]): Список числовых значений.

        Returns:
            list[float]: Список нормализованных значений в диапазоне 
            (0, 1).

        """
        # Среднее значение списка, используется для расчета Z-score
        mean: float = statistics.mean(values)
        # Стандартное отклонение списка; если элементов <= 1, ставим 1.0,
        # чтобы избежать деления на ноль при вычислении Z-score
        std: float = statistics.stdev(values) if len(values) > 1 else 1.0

        # Инициализируем список для результатов
        result: list[float] = []
        for v in values:
             # Z-score
            z: float = (v - mean) / std
             # Сигмоида
            result.append(1 / (1 + math.exp(-z)))
        # Возвращаем результаты
        return result
