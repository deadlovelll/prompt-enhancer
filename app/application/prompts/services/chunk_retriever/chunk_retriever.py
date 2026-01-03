import asyncio
from asyncio import Task

from application.prompts.services.text_searcher import TextSearcher
from application.prompts.services.vector_searcher import VectorSearcher
from domain.user.model import User
from domain.document_chunks.model import DocumentChunk


class ChunkRetriever:
    """
    Сервис для извлечения релевантных чанков документов по текстовому 
    запросу.

    ChunkRetriever выполняет параллельный поиск по двум стратегиям:
        1. Полнотекстовый поиск через TextSearcher.
        2. Векторный поиск через VectorSearcher.

    Позволяет получать два отдельных списка релевантных DocumentChunk:
    один на основе семантического сходства (векторный поиск) и один
    на основе текстового совпадения (полнотекстовый поиск).

    Атрибуты:
        _vector_searcher (VectorSearcher):
            Сервис для выполнения векторного поиска по документам.
        _text_searcher (TextSearcher):
            Сервис для выполнения полнотекстового поиска по документам.
    """
    
    # Слоты для экономии памяти
    __slots__ = ("_text_searcher", "_vector_searcher")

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

    async def retrieve(self, user: User, text: str) -> tuple[
        list[DocumentChunk],
        list[DocumentChunk],
    ]:
        """
        Извлекает релевантные чанки документов по тексту запроса.

        Выполняет параллельный поиск:
            1. Полнотекстовый поиск через TextSearcher.
            2. Векторный поиск через VectorSearcher.

        Args:
            user (User): Текущий пользователь, выполняющий операцию.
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
                self._text_searcher.retrieve(user, text),
            )
            # Создаём задачу для векторного поиска
            vector_task: Task = tg.create_task(
                self._vector_searcher.retrieve(user, text),
            )

        # Получаем результаты после завершения задач
        text_documents: list[DocumentChunk] = text_task.result()
        vector_documents: list[DocumentChunk] = vector_task.result()

        # Возвращаем векторные и текстовые документы
        return vector_documents, text_documents
