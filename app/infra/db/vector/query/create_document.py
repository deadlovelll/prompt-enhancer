class CreateDocumentChunkQuery:
    """
    Генератор SQL-запросов для вставки семантических чанков
    в таблицу `documents` PostgreSQL.
    """

    def get(self) -> str:
        """
        Возвращает SQL-запрос для вставки одного или нескольких чанков
        документа в таблицу `documents`.

        Формат запроса:
            INSERT INTO documents (id, content, embedding, document_id, 
            user_id, access_level)
            VALUES (%s, %s, %s, %s)

        Returns:
            str: SQL-запрос для вставки чанков.

        """
        sql: str = """
        INSERT INTO documents (id, content, embedding, document_id, 
        created_by, access_level)
        VALUES (%s, %s, %s, %s, %s, %s)
        """

        # Возвращаем результат
        return sql
