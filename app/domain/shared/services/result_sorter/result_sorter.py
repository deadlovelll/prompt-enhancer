from domain.document_chunks.model import DocumentChunk


class ResultSorter:
    """
    Модуль для сортировки списка объектов DocumentChunk по их 
    окончательному скору (final_score) по убыванию.
    """

    def sort(
        self,
        chunks: list[DocumentChunk],
    ) -> list[DocumentChunk]:
        """
        Сортирует переданные чанки документов по полю `final_score` по 
        убыванию.

        Args:
            chunks (list[DocumentChunk]): Список чанков документов для 
            сортировки.

        Returns:
            list[DocumentChunk]: Отсортированный список чанков 
            документов с наивысшим `final_score` первым.

        """
        # Используем стандартную функцию sorted с reverse=True
        # Предполагается, что в DocumentChunk определён
        # __lt__ или сравнение по final_score
        return sorted(chunks, reverse=True)
