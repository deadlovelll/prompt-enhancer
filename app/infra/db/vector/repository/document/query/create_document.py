class CreateDocumentChunkQuery:

    def get(self) -> str:
        sql: str = """
        INSERT INTO documents (id, content, embedding, document_id)
        VALUES (%s, %s, %s, %s)
        """

        return sql
