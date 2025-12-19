import numpy as np
import torch

from infra.utils.sentence_transformer import SentenceTranformer


class SentenceEmbedder:
    
    # Слоты для экономии памяти
    __slots__ = ('_sentence_transformer')
    
    def __init__(
        self,
        sentence_transformer: SentenceTranformer,
    ) -> None:
        
        # Эмбеддер предложений
        self._sentence_transformer: SentenceTranformer = sentence_transformer
        
    def embed(self, sentences: list[str]) -> np.ndarray:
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