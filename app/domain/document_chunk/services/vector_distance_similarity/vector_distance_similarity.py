from domain.document_chunk.model import DocumentChunk


class VectorDistanceSimilarity:
    """
    Модуль для конвертации расстояния векторов в коэффициенты похожести.
    """

    def retrieve(
        self,
        all_chunks: list[DocumentChunk],
    ) -> None:
        """
        Для каждого чанка документа с заполненным полем `vec_distance`
        вычисляет поле `vec_similarity` как обратную величину
        (1 / (1 + расстояние)), чтобы преобразовать расстояние в меру 
        похожести.

        Args:
            all_chunks (list[DocumentChunk]): Список чанков документов.

        """
        for chunk in all_chunks:
            if chunk.vec_distance is not None:
                # Преобразуем расстояние в векторное сходство
                chunk.vec_similarity = 1.0 / (1.0 + chunk.vec_distance)
