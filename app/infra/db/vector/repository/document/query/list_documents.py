class ListDocumentsQuery:
    
    def get(self, vectors: list[list[float]]) -> str:
        values_sql: str = ",".join(
            f"('[{','.join(map(str, vec))}]'::vector)" 
            for vec in vectors
        )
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
        GROUP BY d.id, d.document_id, d.content
        ORDER BY distance
        LIMIT 5
        """
        
        return sql