from domain.document.model import DocumentChunk


class TopKSelector:
    
    def select(
        self, 
        chunks: list[DocumentChunk], 
        k: int,
    ) -> list[DocumentChunk]:
        
        return sorted(chunks, key=lambda c: c.fused_score, reverse=True)[:k]