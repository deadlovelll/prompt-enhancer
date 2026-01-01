from domain.document_chunks.model.model import DocumentChunk


class DocumentMerger:
    """
    Модуль для объединения результатов полнотекстового и векторного 
    поиск в единую структуру. Используется после того, как агрегатор 
    назначил векторным документам оценки (vector_score).
    """

    def merge(
        self,
        text_documents: list[DocumentChunk],
        vector_documents: list[DocumentChunk],
    ) -> list[DocumentChunk]:
        """
        Объединяет результаты полнотекстового и векторного поиска.

        Для каждого документа:
        - если он присутствует в обоих списках, обновляет векторные поля 
          (`vec_distance`, `vec_rank`);
        - если он присутствует только в одном, добавляет его как есть.

        Args:
            text_documents (list[DocumentChunk]): Список документов,
                возвращённых полнотекстовым поиском.
            vector_documents (list[DocumentChunk]): Список документов,
                возвращённых векторным поиском, с назначенными 
                векторными оценками.

        Returns:
            list[DocumentChunk]: Список объединённых документов с 
            актуальными векторными оценками и исходными текстовыми 
            данными.

        """
        # Формируем мапу со всеми документами
        all_chunks: dict[str, DocumentChunk] = {}

        # Проходимся по всем релевантным документам,
        # полученными полнотекстовым поиском
        for chunk in text_documents:
            # Вставляем документ в мапу
            all_chunks[chunk.id] = chunk

        # Проходимся по всем релевантным документам,
        # полученными векторным поиском
        for chunk in vector_documents:
            # Если документа еще нет в мапе
            # - вставляем его
            if chunk.id in all_chunks:
                all_chunks[chunk.id].vec_distance = chunk.vec_distance
                all_chunks[chunk.id].vec_rank = chunk.vec_rank
            else:
                # Если он уже есть - добавляем к нему векторный скор
                all_chunks[chunk.id] = chunk

        # Возвращаем результат
        return list(all_chunks.values())
