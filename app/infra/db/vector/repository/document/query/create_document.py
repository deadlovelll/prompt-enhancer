class CreateDocumentChunkQuery:

    def get(self) -> str:
        sql: str = """
        INSERT INTO documents (document_id, chunk_index, content, embedding)
        VALUES (%s, %s, %s, %s::vector)
        RETURNING id;
        """

        return sql
