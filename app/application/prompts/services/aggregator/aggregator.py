from application.prompts.services.result_ranker import ResultRanker
from domain.document_chunks.model.model import DocumentChunk
from domain.document_chunks.services import (
    DocumentMerger,
    FinalScoreCalculator,
    RRFFuser,
    SignalNormalizer,
    VectorDistanceSimilarity,
)
from domain.shared.services import ResultSorter, TopKSelector


class Aggregator:
    """
    Агрегатор результатов текстового и векторного поиска.

    Выполняет последовательную обработку документов:
        1. Объединяет результаты текстового и векторного поиска.
        2. Преобразует расстояние векторов в меру похожести.
        3. Нормализует сигналы релевантности (BM25, векторные).
        4. Применяет RRF-фьюзинг для объединения сигналов.
        5. Выбирает топ-K документов.
        6. Переранжирует результаты с помощью кросс-энкодера.
        7. Вычисляет итоговый финальный скор.
        8. Сортирует документы по финальному скору.

    Поля:
        _document_merger (DocumentMerger): Объединяет текстовые и 
        векторные документы.
        _final_score_calculator (FinalScoreCalculator): Вычисляет 
        итоговый скор документов.
        _result_ranker (ResultRanker): Кросс-энкодер для ранжирования 
        документов.
        _result_sorter (ResultSorter): Сортировка документов по 
        финальному скору.
        _rrf_fuser (RRFFuser): RRF-фьюзинг для объединения сигналов BM25
        и векторных.
        _signal_normalizer (SignalNormalizer): Нормализация скоров 
        документов.
        _top_k_selector (TopKSelector): Выборка топ-K документов.
        _vector_distance_similarity (VectorDistanceSimilarity): 
        Конвертация расстояния векторов в меру похожести.
    """

    # Слоты для экономии памяти
    __slots__ = (
        "_document_merger",
        "_final_score_calculator",
        "_result_ranker",
        "_result_sorter",
        "_rrf_fuser",
        "_signal_normalizer",
        "_top_k_selector",
        "_vector_distance_similarity",
    )

    def __init__(
        self,
        result_ranker: ResultRanker,
        document_merger: DocumentMerger,
        signal_normalizer: SignalNormalizer,
        rrf_fuser: RRFFuser,
        vector_distance_similarity: VectorDistanceSimilarity,
        top_k_selector: TopKSelector,
        final_score_calculator: FinalScoreCalculator,
        result_sorter: ResultSorter,
    ) -> None:

        # Кросс-энкодер для ранжирования результатов
        # векторного поиска
        self._result_ranker: ResultRanker = result_ranker
        # Мержер документов, обьединяющий документы в один массив
        self._document_merger: DocumentMerger = document_merger
        # Нормализатор скоров релевантности документов
        self._signal_normalizer: SignalNormalizer = signal_normalizer
        # RRF фьюзер для оценки
        self._rrf_fuser: RRFFuser = rrf_fuser
        # Модуль для конвертации дистанции векторов
        # в похожесть
        self._vector_distance_similarity: VectorDistanceSimilarity = (
            vector_distance_similarity
        )
        # Селектор для топ-k результатов
        self._top_k_selector: TopKSelector = top_k_selector
        # Модуль для подсчета финального скора
        self._final_score_calculator: FinalScoreCalculator = (
            final_score_calculator
        )
        # Модуль для стортировки результатов
        self._result_sorter: ResultSorter = result_sorter

    async def aggregate_results(
        self,
        text_documents: list[DocumentChunk],
        vector_documents: list[DocumentChunk],
        query: str,
    ) -> list[DocumentChunk]:
        """
        Выполняет агрегирование и ранжирование документов по запросу.

        Args:
            text_documents (list[DocumentChunk]): Результаты 
            полнотекстового поиска (BM25).
            vector_documents (list[DocumentChunk]): Результаты 
            векторного поиска (семантический поиск).
            query (str): Текстовый запрос пользователя.

        Returns:
            list[DocumentChunk]: Список агрегированных и отсортированных
            документов, отсортированных по final_score 
            (наивысший скор первым).

        """
        # Объединяем текстовые и векторные документы в один список
        all_chunks: list[DocumentChunk] = self._document_merger.merge(
            text_documents,
            vector_documents,
        )
        # Преобразуем векторное расстояние в меру похожести
        self._vector_distance_similarity.retrieve(all_chunks)
        # Нормализуем все сигналы (BM25, векторные)
        # для корректного объединения
        self._signal_normalizer.normalize(all_chunks)
        # Объединяем сигналы с помощью RRF-фьюзинга
        self._rrf_fuser.fuse(all_chunks)
        # Выбираем топ-K документов
        chunks: list[DocumentChunk] = self._top_k_selector.select(
            all_chunks,
            5,
        )
        # Переранжируем все документы с учётом
        # дополнительного ранжирования
        self._result_ranker.rank(chunks, query)
        # Вычисляем итоговый score для выбранных документов
        self._final_score_calculator.calculate(chunks)
        # Сортируем документы по final_score
        results: list[DocumentChunk] = self._result_sorter.sort(chunks)
        # Возвращаем результаты
        return results
