import numpy as np
import torch

from infra.utils.sentence_transformer import SentenceTranformer


class SentenceEmbedder:
    """
    Сервис для получения векторных представлений (эмбеддингов) 
    предложений с использованием модели SentenceTransformer.

    Позволяет преобразовать список текстов в numpy-массив эмбеддингов.
    """

    # Слоты для экономии памяти
    __slots__ = ("_sentence_transformer")

    def __init__(
        self,
        sentence_transformer: SentenceTranformer,
    ) -> None:
        """
        Инициализация эмбеддера предложений.

        Args:
            sentence_transformer (SentenceTranformer): Инстанс модели 
            SentenceTransformer.
        """

        # Эмбеддер предложений
        self._sentence_transformer: SentenceTranformer = sentence_transformer

    def embed(self, sentences: list[str]) -> np.ndarray:
        """
        Получает эмбеддинги для списка предложений.

        Args:
            sentences (list[str]): Список текстов для преобразования в 
            эмбеддинги.

        Returns:
            np.ndarray: Массив эмбеддингов размерностью 
            `(len(sentences), embedding_dim)`, нормализованных по 
            L2-норме.
        """
        # Размер батча для обработки
        batch_size: int = 64
        # Получаем векторные эмбеддинги всего текста
        with torch.inference_mode():
            embeddings: np.ndarray = self._sentence_transformer.model.encode(
                sentences,
                batch_size=batch_size,
                convert_to_numpy=True,
                show_progress_bar=False,
                normalize_embeddings=True,
            )
        # Возвращаем результат
        return embeddings
