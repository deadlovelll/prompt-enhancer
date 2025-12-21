import asyncio
from asyncio import Task

from domain.document_chunk.model import DocumentChunk

from application.answers.services.text_searcher import TextSearcher
from application.answers.services.vector_searcher import VectorSearcher


class ChunkRetriever:
    
    # Слоты для экономии памяти 
    __slots__ = ("_vector_searcher", "_text_searcher")
    
    def __init__(
        self,
        vector_searcher: VectorSearcher,
        text_searcher: TextSearcher,
    ) -> None:
        """
        Инициализация ChunkRetriever.

        Args:
            vector_searcher (VectorSearcher): Сервис для векторного 
            поиска.
            text_searcher (TextSearcher): Сервис для полнотекстового 
            поиска.
        """
        # Модуль векторного поиска
        self._vector_searcher: VectorSearcher = vector_searcher
        # Модуль полнотекстового поиска
        self._text_searcher: TextSearcher = text_searcher
        
    async def retrieve(self, text: str) -> tuple[
        list[DocumentChunk], 
        list[DocumentChunk],
    ]:
        """
        Извлекает релевантные чанки документов по тексту запроса.

        Выполняет параллельный поиск:
            1. Полнотекстовый поиск через TextSearcher.
            2. Векторный поиск через VectorSearcher.

        Args:
            text (str): Текстовый запрос, по которому нужно искать 
            документы.

        Returns:
            tuple[list[DocumentChunk], list[DocumentChunk]]:
                - vector_documents: Результаты векторного поиска.
                - text_documents: Результаты полнотекстового поиска.
        """
        # Асинхронная задача для параллельного выполнения поисков
        async with asyncio.TaskGroup() as tg:
            # Создаём задачу для полнотекстового поиска
            text_task: Task = tg.create_task(
                self._text_searcher.retrieve(text)
            )
            # Создаём задачу для векторного поиска
            vector_task: Task = tg.create_task(
                self._vector_searcher.retrieve(text)
            )

        # Получаем результаты после завершения задач
        text_documents: list[DocumentChunk] = text_task.result()
        vector_documents: list[DocumentChunk] = vector_task.result()
        
        # Возвращаем векторные и текстовые документы
        return vector_documents, text_documents