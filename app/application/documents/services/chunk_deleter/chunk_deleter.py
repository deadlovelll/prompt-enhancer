import asyncio

import deal

from domain.shared.exceptions import DatabaseException, UnexpectedException
from infra.db.text.repository.document import TextDocumentRepository
from infra.db.vector.repository.document import VectorDocumentRepository


class ChunkDeleter:

    # Слоты для экономии памяти
    __slots__ = ("_text_repo", "_vector_repo")

    def __init__(
        self,
        text_repo: TextDocumentRepository,
        vector_repo: VectorDocumentRepository,
    ) -> None:
        
        # Репозиторий полнотекстовой базы
        self._text_repo: TextDocumentRepository = text_repo
        # Репозиторий векторной базы
        self._vector_repo: VectorDocumentRepository = vector_repo

    @deal.raises(
        DatabaseException,
        UnexpectedException,
    )
    async def delete(
        self,
        document_id: int,
    ) -> None:
        
        async with asyncio.TaskGroup() as tg:
            # Удаляем чанки из векторной базы данных
            tg.create_task(
                self._text_repo.delete(document_id),
            )
            # Удаляем чанки из полнотекстовой базы данных
            tg.create_task(
                self._vector_repo.delete(document_id),
            )
