from dataclasses import dataclass


@dataclass
class DocumentChunk:
    """
    Доменная модель текстового чанка документа.

    Используется на всех этапах retrieval и ranking пайплайна:
    - полнотекстовый поиск (BM25),
    - векторный поиск,
    - фьюзинг сигналов,
    - переранжирование,
    - финальная сортировка результатов.

    Поля модели могут заполняться постепенно на разных этапах
    обработки запроса.
    """

    # Идентификатор чанка
    id: int | str

    # Идентификатор исходного документа
    document_id: int

    # Текст чанка
    text: str

    # BM25 / полнотекстовый поиск
    bm25_score: float | None = None
    bm25_rank: int | None = None

    # Векторный поиск
    vec_distance: float | None = None
    vec_similarity: float | None = None
    vec_rank: int | None = None

    # Нормализованные сигналы
    bm25_norm: float | None = None
    vec_norm: float | None = None

    # Фьюзинг и финальный скор
    fused_score: float | None = None
    ce_score: float | None = None
    final_score: float | None = None

    def __lt__(self, other: "DocumentChunk") -> bool:
        """
        Сравнивает чанки по финальному скору.

        Используется для сортировки результатов по убыванию
        релевантности (через sorted(..., reverse=True)).

        Если final_score отсутствует, считается равным 0.
        """
        return (self.final_score or 0) < (other.final_score or 0)

    def __eq__(self, other: "DocumentChunk") -> bool:
        """
        Проверяет равенство чанков по финальному скору.

        Чанки считаются равными, если их final_score совпадает.
        """
        return (self.final_score or 0) == (other.final_score or 0)
