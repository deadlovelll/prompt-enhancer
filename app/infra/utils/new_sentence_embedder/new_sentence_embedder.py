import numpy as np
import torch

from infra.utils.embedder_cpp import embedder_cpp
from infra.utils.tokenizer import Tokenizer


class NewSentenceEmbedder:
    """
    Класс для получения эмбеддингов предложений с помощью C++ 
    эмбеддера и токенизатора.

    Атрибуты:
        _embedder (embedder_cpp.Embedder): Экземпляр C++ эмбеддера.
        _tokenizer (Tokenizer): Токенизатор Hugging Face.
    """

    def __init__(
        self,
        tokenizer: Tokenizer,
        embedder: embedder_cpp.Embedder,
    ) -> None:
        """
        Инициализация эмбеддера предложений.

        Args:
            tokenizer (Tokenizer): Экземпляр токенизатора Hugging Face.
            embedder (embedder_cpp.Embedder): Экземпляр C++ эмбеддера.

        """
        # Эмбеддер предложений
        self._embedder: embedder_cpp.Embedder = embedder
        self._tokenizer: Tokenizer = tokenizer

    def embed(
        self,
        sentences: list[str],
        to_list: bool = False,
    ) -> list[list[float]] | np.ndarray:
        """
        Получает эмбеддинги для списка предложений.

        Args:
            sentences (list[str]): Список предложений для преобразования
            в векторное представление.

        Returns:
            np.ndarray: Массив эмбеддингов размером (num_sentences, 
            embedding_dim).

        """
        # Создаем список для тензоров
        all_embeddings = []
        # Размер батча для обработки
        batch_size: int = 64
        # Токенизация предложений в формат тензоров torch
        encodings = self._tokenizer.model(
            sentences,
            padding=True,
            # добавляем паддинг до одинаковой длины
            truncation=True,
            # максимальная длина предложения
            max_length=48,
            # возвращаем тензоры PyTorch
            return_tensors="pt",
        )
        # Извлекаем тензоры input_ids и
        # attention_mask из токенизатора
        input_ids = encodings["input_ids"]
        attention_mask = encodings["attention_mask"]

        # Обработка предложений батчами
        for i in range(0, len(sentences), batch_size):
            # Берём подбатч из input_ids
            batch_input_ids = input_ids[i:i+batch_size]
            # Берём соответствующий подбатч attention_mask
            batch_attention_mask = attention_mask[i:i+batch_size]

            # Инференс через C++ эмбеддер
            batch_embeddings = self._embedder.infer(
                batch_input_ids,
                batch_attention_mask,
            )
            # Добавляем эмбеддинги батча в общий список
            all_embeddings.extend(batch_embeddings)

        # Объединяем все тензоры батчей в
        # один тензор по нулевой оси (батч-ось)
        all_embeddings_tensor = torch.cat(all_embeddings, dim=0)
        # Переносим тензор на CPU и конвертируем в numpy-массив
        # Это нужно, чтобы удобно работать с эмбеддингами в Python
        all_embeddings_numpy = all_embeddings_tensor.cpu().numpy()
        if not to_list:
            # Возвращаем numpy-массив с эмбеддингами всех предложений
            return all_embeddings_numpy
        else:
            # Конвертируем numpy-массив в список
            embedding_list: list[list[float]] = all_embeddings_numpy.tolist()
            # Возвращаем вектора как список списков, содержащие float
            return embedding_list
