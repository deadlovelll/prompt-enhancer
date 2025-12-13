from domain.document.model import DocumentChunk


class ResultSorter:
    
    def sort(
        self,
        chunks: list[DocumentChunk],
    ) -> list[DocumentChunk]:
        
        return sorted(chunks, reverse=True)