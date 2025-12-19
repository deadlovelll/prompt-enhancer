from infra.db.text.repository.document import TextDocumentRepository


class TextCreator:
    
    def __init__(
        self,
        repo: TextDocumentRepository
    ) -> None:
        
        self._repo: TextDocumentRepository = repo
        
    async def create(
        self,
        document_id: int,
        semantic_chunks: list[tuple[str, str]]
    ) -> None:
        
        await self._repo.create(document_id, semantic_chunks)