from domain.document.model import Document


class CombuRanker:
    
    """
    Модуль для комбинированного ранжирования документов на основе
    нормализованных скоров BM25, векторного поиска и предварительного
    векторного скоринга (vector_score).
    """
    
    def rank(
        self, 
        docs: list[Document], 
        bm25_norm: list[float], 
        vec_norm: list[float], 
        weight_bm25: float, 
        weight_vec: float, 
        weight_rerank: float,
    ) -> tuple[dict[int, int], dict[int, int]]:
        
        """
        Рассчитывает комбинированный скоринг документов и формирует 
        ранги для BM25 и векторного поиска.

        Алгоритм:
        1. Вычисляется total_score каждого документа как линейная 
        комбинация:
           weight_bm25 * bm25_norm + weight_vec * vec_norm + 
           weight_rerank * vector_score
        2. Формируются отсортированные списки документов по text_score 
        и vector_score.
        3. Создаются словари рангов (document_id -> ранг) для BM25 и 
        векторного поиска.

        Args:
            docs (list[Document]): Список документов для ранжирования.
            bm25_norm (list[float]): Нормализованные скоры BM25.
            vec_norm (list[float]): Нормализованные скоры векторного 
            поиска.
            weight_bm25 (float): Вес BM25 в итоговом скоринге.
            weight_vec (float): Вес векторного поиска в итоговом 
            скоринге.
            weight_rerank (float): Вес предварительного vector_score в 
            итоговом скоринге.

        Returns:
            tuple[dict[int, int], dict[int, int]]: 
                - ranks_bm25: словарь рангов по BM25 (document_id -> 
                ранг)
                - ranks_vec: словарь рангов по векторному поиску (
                    document_id -> ранг)
        """
        
        # Вычисляем комбинированный total_score 
        # для каждого документа
        for i, d in enumerate(docs):
            d.total_score = (
                weight_bm25 * bm25_norm[i] +
                weight_vec  * vec_norm[i] +
                weight_rerank * d.vector_score 
            )
        
        # Сортируем документы из полнотекстового поиска
        sorted_bm25: list[Document] = sorted(
            docs, 
            key=lambda x: x.text_score, 
            reverse=True,
        )
        # Сортируем документы из векторного поиска
        sorted_vec  = sorted(
            docs, 
            key=lambda x: x.vector_score, 
            reverse=True,
        )

        # Создаем мапы рангов для результатов 
        # полнотекстового поиска
        ranks_bm25: dict[int, int] = {
            d.document_id: i+1 
            for i, d in enumerate(sorted_bm25)
        }
        # Создаем мапы рангов для результатов 
        # векторного поиска
        ranks_vec: dict[int, int]  = {
            d.document_id: i+1 
            for i, d in enumerate(sorted_vec)
        }
        
        # Возвращаем результаты
        return ranks_bm25, ranks_vec