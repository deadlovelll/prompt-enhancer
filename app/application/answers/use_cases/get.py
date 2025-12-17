import deal

from application.answers.services.aggregator import Aggregator
from application.answers.services.text_searcher import TextSearcher
from application.answers.services.vector_searcher import VectorSearcher
from domain.document_chunk.model.model import DocumentChunk
from domain.shared.exceptions import DatabaseException
from infra.utils.word_tokenizer import TextTokenizer


class GetAnswerUseCase:
    """
    Юзкейс для получения релевантных документов по текстовому запросу.

    Выполняет следующие шаги:
        1. Токенизация входного текста с помощью TextTokenizer.
        2. Поиск релевантных документов с помощью TextSearcher (BM25).
        3. Поиск релевантных документов с помощью VectorSearcher 
        (семантический поиск).
        4. Агрегация и ранжирование результатов через Aggregator.

    Исключения:
        DatabaseException: если произошла ошибка при поиске в источниках
        данных.
    """

    # Слоты для экономии памяти
    __slots__ = (
        '_aggregator',
        '_text_searcher',
        '_tokenizer',
        '_vector_searcher',
    )

    def __init__(
        self,
        tokenizer: TextTokenizer,
        text_searcher: TextSearcher,
        vector_searcher: VectorSearcher,
        aggregator: Aggregator,
    ) -> None:

        # Токенизатор
        self._tokenizer: TextTokenizer = tokenizer
        # Модуль полнотекстового поиска
        self._text_searcher: TextSearcher = text_searcher
        # Модуль векторного поиска
        self._vector_searcher: VectorSearcher = vector_searcher
        # Аггрегатор результатов
        self._aggregator: Aggregator = aggregator

    @deal.raises(
        DatabaseException,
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
        # Получаем токены
        tokens: list[str] = self._tokenizer.tokenize(text)
        # Получаем результаты текстового поиска
        text_results: list[DocumentChunk] = (
            await self._text_searcher.retrieve(tokens)
        )
        # Получаем результаты векторного поиска
        vector_results: list[DocumentChunk] = await (
            self._vector_searcher.retrieve(tokens)
        )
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
