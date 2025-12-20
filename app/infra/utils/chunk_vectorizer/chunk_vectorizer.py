import numpy as np

from infra.utils.sentence_transformer import SentenceTranformer


class ChunkVectorizer:
    """
    Класс для преобразования текстовых чанков в векторные представления.

    Атрибуты:
        _sentence_transformer (SentenceTranformer): Объект модели для 
        преобразования текста в векторы.
    """

    # Слоты для экономии памяти
    __slots__ = ("_sentence_transformer")

    def __init__(
        self,
        sentence_transformer: SentenceTranformer,
    ) -> None:
        """
        Инициализация ChunkVectorizer.

        Args:
            sentence_transformer (SentenceTranformer): Экземпляр 
            SentenceTransformer для генерации эмбеддингов.
        """
        # Модель для векторизации чанков
        self._sentence_transformer: SentenceTranformer = sentence_transformer

    def vectorize(
        self,
        chunks: list[str],
    ) -> list[list[float]]:
        """
        Преобразует список текстовых чанков в векторные представления.

        Args:
            chunks (list[str]): Список текстовых чанков для 
            векторизации.

        Returns:
            list[list[float]]: Список эмбеддингов для каждого чанка. 
            Каждый эмбеддинг — это нормализованный вектор фиксированной 
            размерности.
        """
        chunk_embeddings: np.ndarray = self._sentence_transformer.model.encode(
            chunks,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )
        return chunk_embeddings.tolist()
