import deal

from application.documents.services import ChunkDeleter
from domain.shared.exceptions import DatabaseException, UnexpectedException


class DeleteDocumentUseCase:

    # Слоты для экономии памяти
    __slots__ = ("_chunk_deleter")

    def __init__(
        self,
        chunk_deleter: ChunkDeleter,
    ) -> None:
        
        # Модуль для удаления всех чанков связанных с документом
        self._chunk_deleter: ChunkDeleter = chunk_deleter

    @deal.raises(
        DatabaseException,
        UnexpectedException,
    )
    async def execute(self, document_id: int) -> None:
        await self._chunk_deleter.delete(document_id)