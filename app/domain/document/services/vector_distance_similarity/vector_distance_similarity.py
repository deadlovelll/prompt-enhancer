from domain.document.model import DocumentChunk


class VectorDistanceSimilarity:
    
    def retrieve(
        self, 
        all_chunks: list[DocumentChunk]
    ) -> None:
        
        for chunk in all_chunks:
            if chunk.vec_distance is not None:
                chunk.vec_similarity = 1.0 / (1.0 + chunk.vec_distance)