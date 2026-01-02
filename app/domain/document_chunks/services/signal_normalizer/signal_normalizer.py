import math
import statistics

from domain.document_chunks.model import DocumentChunk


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
        bm25_vals: list[tuple[DocumentChunk, float]] = [
            (c, c.bm25_score) for c
            in chunks if c.bm25_score
            is not None
        ]
        vec_vals: list[tuple[DocumentChunk, float]] = [
            (c, c.vec_similarity) for c
            in chunks if c.vec_similarity
            is not None
        ]

        # Если есть значения BM25 — нормализуем 
        # их через Z-score + сигмоиду
        if bm25_vals:
            # Берём только числовые значения для нормализации
            bm25_norm_values = self._zscore_sigmoid(
                [v for _, v in bm25_vals],
            )
            # Распределяем нормализованные значения обратно
            # в соответствующие объекты
            for (chunk, _), norm_val in zip(bm25_vals, bm25_norm_values):
                # сохраняем нормализованный BM25
                chunk.bm25_norm = norm_val

        # Если есть значения векторного сходства — нормализуем так же
        if vec_vals:
            vec_norm_values = self._zscore_sigmoid([v for _, v in vec_vals])
            for (chunk, _), norm_val in zip(vec_vals, vec_norm_values):
                # сохраняем нормализованное векторное сходство
                chunk.vec_norm = norm_val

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
            if std == 0:
                z: float = 0.0
            else:
                z: float = (v - mean) / std
            # Сигмоида
            result.append(1 / (1 + math.exp(-z)))
        # Возвращаем результаты
        return result
