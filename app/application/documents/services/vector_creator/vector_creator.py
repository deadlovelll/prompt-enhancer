import asyncio

from infra.utils import ChunkVectorizer
from infra.db.vector.repository.document import VectorDocumentRepository


class VectorCreator:
    
    # Слоты для экономии памятиg
    __slots__ = ('_vectorizer', '_repo')
    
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
        chunk_id: str,
        chunk_content: str,
    ) -> None:
        
        # Получаем действующий луп
        loop = asyncio.get_running_loop()
        # Запускаем подсчет векторов в неблокирующем потоке
        vector_list: list[list[float]] = await loop.run_in_executor(
            None,
            self._vectorizer.vectorize,
            chunk_content,
        )
        # Записываем чанк в базу данных
        await self._repo.create(
            document_id, 
            chunk_id, 
            chunk_content, 
            vector_list,
        )