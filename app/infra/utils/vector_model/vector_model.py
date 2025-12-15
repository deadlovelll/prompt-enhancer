import fasttext
from fasttext.FastText import _FastText


class VectorModel:
    
    def __init__(
        self,
    ) -> None:
        
        self.model: _FastText
        
    def init_model(self) -> None:
        """
        Инициализация векторизатора.

        Загружает предобученную модель FastText для русского языка.
        """
        # Инициализируем модель
        self.model = fasttext.load_model(
            "infra/utils/data/cc.ru.300.bin",
        )
        self.model.get_word_vector("Текст для прогрева")