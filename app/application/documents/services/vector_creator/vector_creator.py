import asyncio

from infra.db.vector.repository.document import VectorDocumentRepository
from infra.utils import ChunkVectorizer


class VectorCreator:

    # Слоты для экономии памятиg
    __slots__ = ("_repo", "_vectorizer")

    def __init__(
        self,
        vectorizer: ChunkVectorizer,
        repo: VectorDocumentRepository,
    ) -> None:

        # Эмбеддер для чанков текста
        self._vectorizer: ChunkVectorizer = vectorizer
        # Репозиторий векторной базы
        self._repo = VectorDocumentRepository = repo

    async def create(
        self,
        document_id: int,
        semantic_chunks: list[tuple[str, str]]
    ) -> None:
        
        # Распаковываем текста чанков
        text_chunks: list[str] = [chunk[1] for chunk in semantic_chunks]
        # Получаем действующий луп
        loop = asyncio.get_running_loop()
        # Запускаем подсчет векторов в неблокирующем потоке
        vector_list: list[list[float]] = await loop.run_in_executor(
            None,
            self._vectorizer.vectorize,
            text_chunks,
        )
        # Записываем чанк в базу данных
        await self._repo.create(document_id, semantic_chunks, vector_list)
