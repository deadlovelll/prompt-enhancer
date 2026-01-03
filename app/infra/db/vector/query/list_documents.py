class ListDocumentsQuery:
    """
    Генератор SQL-запросов для поиска документов по векторным 
    эмбеддингам.

    Используется для поиска наиболее релевантных документов в базе
    по списку векторов, с учётом уровня доступа пользователя.
    """

    def get(self, vectors: list[list[float]]) -> str:
        """
        Формирует SQL-запрос для поиска топ-5 документов, ближайших к 
        переданным векторным представлениям.

        Args:
            vectors (list[list[float]]): Список векторов для поиска. 
                Каждый вектор — это список чисел с плавающей точкой.

        Returns:
            str: Параметризированный SQL-запрос, который можно 
            использовать с psycopg для выполнения поиска.

        Примечания:
            - Используется конструкция WITH query_vectors(v) AS 
            (VALUES ...), чтобы передать список векторов в запрос.
            - CROSS JOIN с documents позволяет вычислять расстояние 
            между каждым документом и каждым вектором.
            - WHERE d.access_level <= %s фильтрует документы по уровню 
            доступа.
            - MIN(d.embedding <-> q.v::vector) вычисляет минимальное 
            расстояние между документом и любым из переданных векторов.
            - LIMIT 5 возвращает только топ-5 ближайших документов.
        """
        # Формируем placeholder-ы для VALUES в запросе
        # Каждый вектор будет передан через параметр %s
        values_sql: str = ",".join(["(%s)"] * len(vectors))
        # Формируем сам SQL-запрос с 
        # CROSS JOIN и фильтром по access_level
        sql: str = f"""
        WITH query_vectors(v) AS (
            VALUES {values_sql}
        )
        SELECT 
            d.id, 
            d.document_id, 
            d.content, 
            MIN(d.embedding <-> q.v::vector) AS distance
        FROM documents d
        CROSS JOIN query_vectors q
        WHERE d.access_level <= %s
        GROUP BY d.id, d.document_id, d.content
        ORDER BY distance
        LIMIT 5
        """

        # Возвращаем результат
        return sql
