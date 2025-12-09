import fasttext
from fasttext.FastText import _FastText

import numpy as np
import torch
from torch import Tensor


class Vectorizer:
    
    """
    Класс для векторизации списка слов с использованием модели FastText.

    Загружает модель FastText один раз при инициализации и предоставляет
    метод для преобразования списка токенов в векторы.

    Атрибуты:
        _model (_FastText): экземпляр загруженной модели FastText.
    """
    
    # Слоты для более оптимального использования памяти
    __slots__ = (
        "_model"
    )
    
    def __init__(
        self,
    ) -> None:
        
        """
        Инициализация векторизатора.

        Загружает предобученную модель FastText для русского языка.
        """
        
        # Инициализируем модель
        self._model: _FastText = fasttext.load_model(
            "infra/utils/data/cc.ru.300.bin"
        )
        
    def vectorize(
        self,
        tokens: list[str],
    ) -> list[list[float]]:
        
        # Получаем векторы слов через NumPy
        vectors_np: np.ndarray = np.stack(
            [self._model.get_word_vector(t) for t in tokens], 
            axis=0
        )
        # Конвертируем в Torch Tensor
        vectors_torch: Tensor = torch.tensor(vectors_np, dtype=torch.float32)
        # Преобразуем в список списков для удобного хранения или передачи
        vectors_list: list[list[float]] = vectors_torch.tolist()
        # Возвращаем результат
        return vectors_list
        