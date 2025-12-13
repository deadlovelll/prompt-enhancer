from application.answers.services.vector_ranker import VectorRanker
from domain.document.model.model import DocumentChunk
from domain.document.services import (
    CombuRanker,
    DocumentMerger,
    RRFFuser,
    SignalNormalizer,
    VectorDistanceSimilarity
)
        
def select_topK(chunks: list[DocumentChunk], k: int) -> list[DocumentChunk]:
    return sorted(chunks, key=lambda c: c.fused_score, reverse=True)[:k]

def sort_output(chunks: list[DocumentChunk]) -> list[DocumentChunk]:
    return sorted(chunks, key=lambda c: c.final_score, reverse=True)

def compute_final_score(
    chunks: list[DocumentChunk],
    w_ce=0.7,
    w_fused=0.2,
    w_bm25=0.1,
):
    for c in chunks:
        c.final_score = (
            w_ce * (c.ce_score or 0.0)
            + w_fused * (c.fused_score or 0.0)
            + w_bm25 * (c.bm25_norm or 0.0)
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
        '_combu_ranker',
        '_document_merger',
        '_rrf_fuser',
        '_signal_normalizer',
        '_vector_ranker',
        '_vector_distance_similarity',
    )

    def __init__(
        self,
        vector_ranker: VectorRanker,
        document_merger: DocumentMerger,
        signal_normalizer: SignalNormalizer,
        combu_ranker: CombuRanker,
        rrf_fuser: RRFFuser,
        vector_distance_similarity: VectorDistanceSimilarity,
    ) -> None:
        """
        Инициализация аггрегатора с компонентами ранжирования.

        Args:
            vector_ranker (VectorRanker): Ранжер векторных документов.
            document_merger (DocumentMerger): Класс для объединения 
            результатов.
            signal_normalizer (SignalNormalizer): Нормализатор скоров.
            combu_ranker (CombuRanker): Основной комбинированный ранкер.
            rrf_fuser (RRFRanker): Дополнительный реранкер на основе 
            RRF.

        """
        # Кросс-энкодер для ранжирования результатов
        # векторного поиска
        self._vector_ranker: VectorRanker = vector_ranker
        # Мержер документов, обьединяющий документы в один массив
        self._document_merger: DocumentMerger = document_merger
        # Нормализатор скоров релевантности документов
        self._signal_normalizer: SignalNormalizer = signal_normalizer
        # Основной ранкер результатов
        self._combu_ranker = combu_ranker
        # Дополнительный реранкер результатов
        self._rrf_fuser = rrf_fuser
        self._vector_distance_similarity = vector_distance_similarity

    async def aggregate_results(
        self,
        text_documents: list[DocumentChunk],
        vector_documents: list[DocumentChunk],
        query: str,
        weight_bm25: float = 0.5,
        weight_vec: float = 0.3,
        weight_rerank: float = 0.7,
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
        
        # Обьединяем документы в единый массив
        all_chunks: list[DocumentChunk] = self._document_merger.merge(
            text_documents,
            vector_documents,
        )
        self._vector_distance_similarity.retrieve(all_chunks)
        self._signal_normalizer.normalize(all_chunks)
        self._rrf_fuser.fuse(all_chunks)
        
        chunks = select_topK(all_chunks, 5)

        self._vector_ranker.rank(all_chunks, query)
        compute_final_score(chunks)

        sortedc = sort_output(chunks)
        print(sortedc)
        return sortedc
