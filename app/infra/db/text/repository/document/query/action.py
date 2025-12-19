class ActionCreator:
    
    def create(
        self,
        document_id: int,
        semantic_chunks: list[tuple[str, str]]
    ) -> list[dict[str, str | dict[str, int | str]]]:
        
        actions: list[dict[str, str | dict[str, int | str]]] = [
            {
                "_op_type": "index",
                "_index": "document",
                "_id": chunk_id,
                "_source": {
                    "document_id": document_id,
                    "text": content,
                }
            }
            for chunk_id, content in semantic_chunks
        ]
        
        return actions