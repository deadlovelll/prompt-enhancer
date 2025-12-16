from domain.document_chunk.model.model import DocumentChunk


class DocumentMerger:
    """
    Класс для объединения результатов полнотекстового и векторного 
    поиск в единую структуру. Используется после того, как агрегатор 
    назначил векторным документам оценки (vector_score).
    """

    def merge(
        self,
        text_documents: list[DocumentChunk],
        vector_documents: list[DocumentChunk],
    ) -> list[DocumentChunk]:
        # Формируем мапу со всеми документами
        all_chunks: dict[int | str, DocumentChunk] = {}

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
