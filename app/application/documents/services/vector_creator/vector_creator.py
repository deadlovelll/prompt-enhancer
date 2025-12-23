import asyncio

from infra.db.vector.repository.document import VectorDocumentRepository
from infra.utils import NewSentenceEmbedder


class VectorCreator:

    # Слоты для экономии памяти
    __slots__ = ("_repo", "_new_embedder")

    def __init__(
        self,
        new_embedder: NewSentenceEmbedder,
        repo: VectorDocumentRepository,
    ) -> None:

        # Репозиторий векторной базы
        self._repo = VectorDocumentRepository = repo
        self._new_embedder: NewSentenceEmbedder = new_embedder

    async def create(
        self,
        document_id: int,
        semantic_chunks: list[tuple[str, str]],
    ) -> None:

        # Распаковываем текста чанков
        text_chunks: list[str] = [chunk[1] for chunk in semantic_chunks]
        # Получаем действующий луп
        loop = asyncio.get_running_loop()
        # Запускаем подсчет векторов в неблокирующем потоке
        vector_list_raw = await loop.run_in_executor(
            None,
            self._new_embedder.embed,
            text_chunks,
            True
        )
        vector_list: list[list[float]] = vector_list_raw 
        # Записываем чанк в базу данных
        await self._repo.create(document_id, semantic_chunks, vector_list)
