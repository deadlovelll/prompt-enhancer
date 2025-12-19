class TupleCreator:
    """
    Сервис для преобразования семантических чанков и их эмбеддингов
    в кортежи, пригодные для массовой вставки в базу данных.

    Объединяет идентификатор чанка, текст, эмбеддинг и идентификатор 
    документа в единый формат.
    """
    
    def create(
        self, 
        semantic_chunks: list[tuple[str, str]], 
        embeddings: list[list[float]], 
        document_id: int,
    ) -> list[tuple[str, str, str, int]]:
        """
        Преобразует список семантических чанков и эмбеддингов
        в формат для вставки в базу.

        Args:
            semantic_chunks (list[tuple[str, str]]): Список чанков в 
            формате `(chunk_id, chunk_text)`.
            embeddings (list[list[float]]): Список векторных 
            представлений для каждого чанка.
            document_id (int): Идентификатор документа, к которому 
            относятся чанки.

        Returns:
            list[tuple[str, str, str, int]]: Список кортежей в формате 
            `(chunk_id, text, embedding_str, document_id)`, где 
            `embedding_str` — это строковое представление вектора.

        """
        # Преобразуем каждый чанк и его эмбеддинг в кортеж для вставки
        result: list[tuple[str, str, str, int]] = [
            (
                # Идентификатор чанка
                chunk_id,
                # Текст чанка
                content,
                # Эмбеддинг в виде строки
                f"[{','.join(map(str, emb))}]",
                # Идентификатор документа
                document_id
            )
            for (chunk_id, content), emb in zip(semantic_chunks, embeddings)
        ]
        
        # Возвращаем сформированные кортежи
        return result