from application.answers.services.result_ranker import ResultRanker
from domain.document.model.model import DocumentChunk
from domain.shared.services import TopKSelector, ResultSorter
from domain.document.services import (
    FinalScoreCalculator,
    DocumentMerger,
    RRFFuser,
    SignalNormalizer,
    VectorDistanceSimilarity,
)


class Aggregator:
    """
    Класс для агрегации и объединения результатов полнотекстового
    и векторного поиска, с нормализацией, комбинированным ранжированием
    и RRF-реранкингом.

    Используется для получения единого списка документов с total_score,
    который учитывает все источники сигналов релевантности.
    """

    # Слоты для экономии памяти
    __slots__ = (
        '_document_merger',
        '_rrf_fuser',
        '_signal_normalizer',
        '_result_ranker',
        '_vector_distance_similarity',
        '_top_k_selector',
        '_final_score_calculator',
        '_result_sorter'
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
        Основной метод агрегирования результатов поиска.

        Последовательность шагов:
        1. Ранжирование векторных документов через vector_ranker.
        2. Объединение текстовых и векторных документов в один словарь.
        3. Нормализация скоров BM25 и векторного поиска через 
        signal_normalizer.
        4. Комбинированный расчет итогового скоринга через combu_ranker.
        5. Дополнительный реранкинг с помощью RRF через rrf_fuser.
        6. Сортировка документов по total_score по убыванию.

        Args:
            text_documents (list[DocumentChunk]): Результаты полнотекстового 
            поиска.
            vector_documents (list[DocumentChunk]): Результаты векторного 
            поиска.
            query (str): Исходный текстовый запрос пользователя.
            weight_bm25 (float, optional): Вес BM25 для комбинированного
            ранкинга. Defaults to 0.5.
            weight_vec (float, optional): Вес векторного поиска для 
            комбинированного ранкинга. Defaults to 0.3.
            weight_rerank (float, optional): Вес дополнительного 
            реранкинга. Defaults to 0.7.

        Returns:
            list[DocumentChunk]: Список объединённых документов, 
            отсортированных по total_score.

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
