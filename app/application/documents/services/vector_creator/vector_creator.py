import asyncio

from infra.utils import Vectorizer
from infra.db.vector.repository.document import VectorDocumentRepository


class VectorCreator:
    
    __slots__ = ('_vectorizer', '_repo')
    
    def __init__(
        self,
        vectorizer: Vectorizer,
        repo: VectorDocumentRepository,
    ) -> None:
        
        self._vectorizer: Vectorizer = vectorizer
        self._repo = VectorDocumentRepository = repo
        
    async def create(self, sentences: list[str]) -> None:
        # Получаем действующий луп
        loop = asyncio.get_running_loop()
        # Запускаем подсчет векторов в неблокирующем потоке
        vector_list: list[list[float]] = await loop.run_in_executor(
            None,
            self._vectorizer.vectorize,
            sentences,
        )
        await self._repo.create()