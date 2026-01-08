class CreateDocumentHistoryQuery:
    """
    Генератор SQL-запросов для вставки истории загрузки документов в 
    PostgreSQL.
    """

    def get(self) -> str:
        """
        Возвращает SQL-запрос для вставки истории загрузки документов в 
        таблицу `document_history`.

        Формат запроса:
            INSERT INTO documents (document_id, name, created_by, 
            created_by_name, access_level)
            VALUES (%s, %s, %s, %s, %s)

        Returns:
            str: SQL-запрос для вставки чанков.

        """
        sql: str = """
        INSERT INTO document_history (document_id, document_name, 
        created_by, created_by_name, access_level)
        VALUES (%s, %s, %s, %s, %s)
        """

        # Возвращаем результат
        return sql
