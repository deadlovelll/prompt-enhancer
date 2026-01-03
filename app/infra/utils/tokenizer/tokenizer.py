from transformers import AutoTokenizer


class Tokenizer:
    """
    Обёртка для токенизатора Hugging Face Transformers.

    Использует предобученную модель 
    "sentence-transformers/all-MiniLM-L6-v2"
    для преобразования текста в токены, подходящие для последующей
    векторизации или подачи на модель.

    Атрибуты:
        model (transformers.PreTrainedTokenizer): Объект токенизатора,
        загруженный из Hugging Face.
    """
    
    def __init__(self) -> None:
        """
        Инициализация токенизатора.

        Загружает предобученный токенизатор модели
        "sentence-transformers/all-MiniLM-L6-v2" для последующего
        использования.
        """
        self.model = AutoTokenizer.from_pretrained(
            "sentence-transformers/all-MiniLM-L6-v2",
        )
