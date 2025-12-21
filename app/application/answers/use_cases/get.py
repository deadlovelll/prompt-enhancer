import deal

from application.answers.services.aggregator import Aggregator
from application.answers.services import ChunkRetriever
from domain.document_chunk.model.model import DocumentChunk
from domain.shared.exceptions import (
    DatabaseException, 
    NoRelevantDataException,
    UnexpectedException,
)


class GetAnswerUseCase:
    """
    Юзкейс для получения релевантных документов по текстовому запросу.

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
    )

    def __init__(
        self,
        chunk_retriever: ChunkRetriever,
        aggregator: Aggregator,
    ) -> None:

        # Аггрегатор результатов
        self._aggregator: Aggregator = aggregator
        # Ретривер чанков
        self._chunk_retriever: ChunkRetriever = chunk_retriever

    @deal.raises(
        DatabaseException,
        NoRelevantDataException,
        UnexpectedException,
    )
    async def execute(self, text: str) -> list[DocumentChunk]:
        """
        Выполняет поиск и ранжирование релевантных документов по 
        заданному запросу.

        Args:
            text (str): Текстовый запрос пользователя.

        Returns:
            list[DocumentChunk]: Список релевантных чанков документов, 
            отсортированных по итоговому скору.

        """
        vector_results: list[DocumentChunk]
        text_results: list[DocumentChunk]
        
        # Получаем результаты для векторного и
        # полнотекстового поиска 
        vector_results, text_results = (
            await self._chunk_retriever.retrieve(text)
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
        # Возвращаем результат
        return aggregated_results
