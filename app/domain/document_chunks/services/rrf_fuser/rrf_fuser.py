import math
import statistics

from domain.document_chunks.model import DocumentChunk


class RRFFuser:
    """
    Применяет RRF (Reciprocal Rank Fusion) для объединения рангов
    документов из разных сигналов (BM25 и векторного поиска).
    
    Метод fuse модифицирует объекты DocumentChunk на месте,
    присваивая им новое поле `fused_score`.
    """

    def fuse(self, chunks: list[DocumentChunk]) -> None:
        """
        Рассчитывает RRF-скор для каждого чанка документов.

        RRF-скор вычисляется по формуле:
            score = sum(1 / (K + rank)) для каждого доступного ранга
        
        Аргументы:
            chunks (list[DocumentChunk]): Список объектов DocumentChunk,
                содержащих ранги bm25_rank и/или vec_rank.
        
        Возвращает:
            None. Значение `fused_score` присваивается на месте каждому 
            объекту.
        """
        # константа для RRF сглаживания
        K: int = 60
        # список raw RRF для последующей нормализации
        rrf_scores: list[float] = []

        # Считаем raw RRF для каждого чанка
        for c in chunks:
            score: float = 0.0
            # Добавляем вклад BM25, если есть ранг
            if c.bm25_rank is not None:
                score += 1 / (K + c.bm25_rank)
            # Добавляем вклад векторного ранга, если есть ранг
            if c.vec_rank is not None:
                score += 1 / (K + c.vec_rank)
            # Сохраняем raw RRF в объекте и в списке для нормализации
            c.fused_score = score
            rrf_scores.append(score)

        # Нормализация через Z-score + сигмоиду
        if rrf_scores:
            # среднее значение списка
            mean: float = statistics.mean(rrf_scores)
            # std, защищаем от деления на ноль
            std: float = (
                statistics.stdev(rrf_scores) 
                if len(rrf_scores) > 1 else 1.0
            )
            # Нормализация каждого fused_score
            for c in chunks:
                if std == 0:
                    z: float = 0.0
                else:
                    # Z-score
                    z: float = (c.fused_score - mean) / std
                # сигмоида → диапазон (0,1)
                c.fused_score = 1 / (1 + math.exp(-z))
