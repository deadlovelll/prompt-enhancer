from domain.document_chunks.model import DocumentChunk


class FinalScoreCalculator:
    """
    Вычисляет окончательный скор (final_score) для каждого чанка 
    документа на основе комбинированного взвешенного суммирования 
    нескольких сигналов: cross-encoder, fused_score и 
    нормализованного BM25.
    """

    def calculate(
        self,
        chunks: list[DocumentChunk],
        w_ce=0.7,
        w_fused=0.2,
        w_bm25=0.05,
        w_vec=0.05,
    ) -> None:
        """
        Вычисляет `final_score` для каждого элемента в `chunks` и 
        сохраняет его в соответствующем поле объекта `DocumentChunk`.

        Args:
            chunks (list[DocumentChunk]): Список чанков документов для 
            расчета финального скора.
            w_ce (float, optional): Вес cross-encoder score. По 
            умолчанию 0.7.
            w_fused (float, optional): Вес объединённого скорa 
            (fused_score). По умолчанию 0.2.
            w_bm25 (float, optional): Вес нормализованного BM25 
            (bm25_norm). По умолчанию 0.1.

        Returns:
            None: Результат сохраняется непосредственно в атрибут 
            `final_score` каждого `DocumentChunk`.

        """
        for c in chunks:
            c.final_score = (
                w_ce * (c.ce_score or 0.0) +
                w_fused * (c.fused_score or 0.0) +
                w_bm25 * (c.bm25_norm or 0.0) +
                w_vec * (c.vec_norm or 0.0)
            )
