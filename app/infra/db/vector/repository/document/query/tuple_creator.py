class TupleCreator:
    
    def create(
        self, 
        semantic_chunks: list[tuple[str, str]], 
        embeddings: list[list[float]], 
        document_id: int,
    ) -> list[tuple[str, str, str, int]]:
        
        result: list[tuple[str, str, str, int]] = [
            (
                chunk_id,
                content,
                f"[{','.join(map(str, emb))}]",
                document_id
            )
            for (chunk_id, content), emb in zip(semantic_chunks, embeddings)
        ]
        
        return result