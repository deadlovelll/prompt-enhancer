from application.answers.services.aggregator import Aggregator
from application.answers.services.text_searcher import TextSearcher
from application.answers.services.vector_searcher import VectorSearcher
from domain.text_document.model import TextDocument
from domain.vector_document.model import VectorDocument
from infra.utils.tokenizer import TextTokenizer


class GetAnswerUseCase:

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

    async def execute(self, text: str) -> list[str]:
        # Получаем токены
        tokens: list[str] = self._tokenizer.tokenize(text)
        # Получаем результаты текстового поиска
        text_results: list[TextDocument] = await self._text_searcher.retrieve(
            tokens,
        )
        # Получаем результаты векторного поиска
        vector_results: list[VectorDocument] = await (
            self._vector_searcher.retrieve(tokens)
        )
