from domain.document.model import Document


class RRFRanker:
    
    """
    Класс для повторного ранжирования документов с использованием
    метода Reciprocal Rank Fusion (RRF).

    Метод RRF комбинирует ранги документов из нескольких источников
    в единый скор.
    """
    
    def rerank(
        self, 
        docs: list[Document], 
        ranks_bm25: dict[int, int], 
        ranks_vec: dict[int, int],
    ) -> None:
        
        """
        Применяет RRF для объединения рангов документов из двух 
        источников.

        Алгоритм:
        - Для каждого документа берём его ранг в BM25 и в векторном 
        поиске.
        - Вычисляем RRF-score как сумму 1 / (K + rank) для каждого 
        источника.
        - Умножаем RRF-score на коэффициент (0.1) и добавляем к 
        total_score документа.

        Args:
            docs (list[Document]): Список документов для переоценки.
            ranks_bm25 (dict[int, int]): Ранги документов по BM25. 
                                         Ключ — document_id, 
                                         значение — ранг.
            ranks_vec (dict[int, int]): Ранги документов по векторному 
            поиску.
                                         Ключ — document_id, 
                                         значение — ранг.

        Notes:
            - K (int): параметр RRF для сглаживания низких рангов.
            - Если документ отсутствует в одном из источников, 
            используется ранг K.
            - total_score документа увеличивается инкрементально.
        """
        
        # сглаживающий параметр RRF
        K: int = 60 
        for d in docs:
            # получаем RRF для BM25 (или используем K, 
            # если документа нет в списке)
            r_b: float = 1 / (K + ranks_bm25.get(d.document_id, K))
            # получаем RRF для векторного поиска
            r_v: float = 1 / (K + ranks_vec.get(d.document_id, K))
            # комбинируем обе оценки
            rrf_score: float = r_b + r_v
            # добавляем скор к total_score с 
            # коэффициентом масштабирования
            d.total_score += rrf_score * 0.1