from domain.document_chunks.model import DocumentChunk


class TopKSelector:
    """
    Модуль для выборки топ-K чанков документов по их объединённой оценке 
    `fused_score`.
    """

    def select(
        self,
        chunks: list[DocumentChunk],
        k: int,
    ) -> list[DocumentChunk]:
        """
        Сортирует переданные чанки документов по полю `fused_score` по 
        убыванию и возвращает только первые `k` элементов.

        Args:
            chunks (list[DocumentChunk]): Список чанков документов для 
            выбора топ-K.
            k (int): Количество чанков, которые нужно вернуть.

        Returns:
            list[DocumentChunk]: Отсортированный список из `k` чанков с 
            наивысшим `fused_score`.

        """
        return sorted(chunks, key=lambda c: c.fused_score, reverse=True)[:k]
