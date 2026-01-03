import deal

from application.prompts.services import ChunkRetriever
from application.prompts.services.aggregator import Aggregator
from domain.user.model import User
from domain.document_chunks.model.model import DocumentChunk
from domain.prompts.services import PromptFormatter
from domain.shared.exceptions import (
    DatabaseException,
    NoRelevantDataException,
    UnexpectedException,
)


class GetAnswerUseCase:
    """
    Юзкейс для получения llm-промпта, содержащего чанки с реелвантной 
    информацией

    Выполняет следующие шаги:
        1. Поиск релевантных документов с помощью TextSearcher (BM25).
        2. Поиск релевантных документов с помощью VectorSearcher 
        (семантический поиск).
        3. Агрегация и ранжирование результатов через Aggregator.

    Исключения:
        DatabaseException: если произошла ошибка при поиске в источниках
        данных.
        NoRelevantDataException: если релевантная информация не найдена.
        UnexpectedException: если произошла неождианная ошибка.
    """

    # Слоты для экономии памяти
    __slots__ = (
        "_aggregator",
        "_chunk_retriever",
        "_prompt_formatter",
    )

    def __init__(
        self,
        chunk_retriever: ChunkRetriever,
        aggregator: Aggregator,
        prompt_formatter: PromptFormatter,
    ) -> None:

        # Аггрегатор результатов
        self._aggregator: Aggregator = aggregator
        # Ретривер чанков
        self._chunk_retriever: ChunkRetriever = chunk_retriever
        # Форматтер промпта
        self._prompt_formatter: PromptFormatter = prompt_formatter

    @deal.raises(
        DatabaseException,
        NoRelevantDataException,
        UnexpectedException,
    )
    async def execute(self, user: User, text: str) -> str:
        """
        Выполняет поиск, ранжирование релевантных документов по 
        заданному запросу и формирование llm-промпта.

        Args:
            text (str): Текстовый запрос пользователя.

        Returns:
            str: Промпт для последующего использования llm, содержащий 
            текста релевантных чанков документов.

        """
        vector_results: list[DocumentChunk]
        text_results: list[DocumentChunk]

        # Получаем результаты для векторного и
        # полнотекстового поиска
        vector_results, text_results = (
            await self._chunk_retriever.retrieve(user, text)
        )
        # Если нет результатов - прокидываем ошибку
        if not text_results and not vector_results:
            raise NoRelevantDataException()
        # Получаем агрегированные результаты
        aggregated_results: list[DocumentChunk] = (
            await self._aggregator.aggregate_results(
                text_results,
                vector_results,
                text,
            )
        )
        # Формируем промпт для последюущей передачи llm
        prompt: str = self._prompt_formatter.fmt(aggregated_results)
        # Возвращаем результат
        return prompt
