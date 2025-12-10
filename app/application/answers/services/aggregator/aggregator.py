from app.domain.document.model.model import Document
from application.answers.services.vector_ranker import VectorRanker
from domain.document.services import (
    DocumentMerger, 
    SignalNormalizer, 
    CombuRanker,
    RRFRanker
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
        '_vector_ranker', 
        '_document_merger', 
        '_signal_normalizer',
        '_combu_ranker',
        '_rrf_ranker',
    )

    def __init__(
        self,
        vector_ranker: VectorRanker,
        document_merger: DocumentMerger,
        signal_normalizer: SignalNormalizer,
        combu_ranker: CombuRanker,
        rrf_ranker: RRFRanker,
    ) -> None:
        
        """
        Инициализация аггрегатора с компонентами ранжирования.

        Args:
            vector_ranker (VectorRanker): Ранжер векторных документов.
            document_merger (DocumentMerger): Класс для объединения 
            результатов.
            signal_normalizer (SignalNormalizer): Нормализатор скоров.
            combu_ranker (CombuRanker): Основной комбинированный ранкер.
            rrf_ranker (RRFRanker): Дополнительный реранкер на основе 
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
        self._rrf_ranker = rrf_ranker

    async def aggregate_results(
        self,
        text_documents: list[Document],
        vector_documents: list[Document],
        query: str,
        weight_bm25: float = 0.5,
        weight_vec: float = 0.3,
        weight_rerank: float = 0.7,
    ) -> list[Document]:
        
        """
        Основной метод агрегирования результатов поиска.

        Последовательность шагов:
        1. Ранжирование векторных документов через vector_ranker.
        2. Объединение текстовых и векторных документов в один словарь.
        3. Нормализация скоров BM25 и векторного поиска через 
        signal_normalizer.
        4. Комбинированный расчет итогового скоринга через combu_ranker.
        5. Дополнительный реранкинг с помощью RRF через rrf_ranker.
        6. Сортировка документов по total_score по убыванию.

        Args:
            text_documents (list[Document]): Результаты полнотекстового 
            поиска.
            vector_documents (list[Document]): Результаты векторного 
            поиска.
            query (str): Исходный текстовый запрос пользователя.
            weight_bm25 (float, optional): Вес BM25 для комбинированного
            ранкинга. Defaults to 0.5.
            weight_vec (float, optional): Вес векторного поиска для 
            комбинированного ранкинга. Defaults to 0.3.
            weight_rerank (float, optional): Вес дополнительного 
            реранкинга. Defaults to 0.7.

        Returns:
            list[Document]: Список объединённых документов, 
            отсортированных по total_score.
        """
        
        bm25_norm: list[float]
        vec_norm: list[float]
        ranks_bm25: dict[int, int]
        ranks_vec: dict[int, int]

        # Получаем скоры по векторному поиску
        self._vector_ranker.rank(vector_documents, query)
        # Обьединяем документы в единый массив
        all_docs: dict[int, Document] = self._document_merger.merge(
            text_documents,
            vector_documents,
        )
        # Извлекаем все значения документов
        docs: list[Document] = list(all_docs.values())
        
        # Нормализуем скоры по документам
        bm25_norm, vec_norm = self._signal_normalizer.normalize(docs)

        # Получаем основную итоговую оценку
        ranks_bm25, ranks_vec = self._combu_ranker.rank(
            docs, 
            bm25_norm, 
            vec_norm, 
            weight_bm25, 
            weight_vec, 
            weight_rerank,
        )
        # Проводим дополнительный рескоринг 
        self._rrf_ranker.rerank(docs, ranks_bm25, ranks_vec)
        # Сортируем список
        docs = sorted(docs, key=lambda x: x.total_score, reverse=True)
        # Возвращаем результат
        return docs