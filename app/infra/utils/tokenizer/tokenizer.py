import re

from tokenizers import Tokenizer 
from tokenizers.models import WordLevel
from tokenizers.pre_tokenizers import WhitespaceSplit
from tokenizers.normalizers import NFC


class TextTokenizer:
    
    """
    Класс для токенизации текста с помощью HuggingFace Tokenizers.

    Использует модель WordLevel с пустым словарём и пре-токенизатор
    WhitespaceSplit, а также нормализатор NFC. Токенизатор возвращает
    только слова (буквы и цифры), пунктуация удаляется.

    Применение:
        >>> tokenizer = TextTokenizer()
        >>> tokenizer.tokenize("Привет, как дела?")
        ['Привет', 'как', 'дела']

    Методы:
        tokenize(text: str) -> list[str]:
            Разбивает текст на токены в порядке появления, без 
            пунктуации.
    """
    
    # Слоты для экономии памяти
    __slots__ = (
        "_tokenizer",
    )
    
    def __init__(
        self,
    ) -> None:
        
        """
        Инициализирует токенизатор HuggingFace для последующей
        работы с текстом.
        """
        
        # Ининициализируем токенизатор
        self._tokenizer = Tokenizer(WordLevel({}, unk_token="[UNK]"))
        # Устанавливаем нормализатор 
        self._tokenizer.normalizer = NFC()
        # Устанавливаем пре-токенизатор
        self._tokenizer.pre_tokenizer = WhitespaceSplit()
    
    def tokenize(
        self,
        text: str
    ) -> list[str]:
        
        """
        Разбивает входной текст на токены с помощью HuggingFace.

        Параметры:
            text (str): исходный текст.

        Возвращает:
            list[str]: список токенов в порядке появления, 
            нормализаованные, без пукнтации.

        Пример:
            >>> t = Tokenizer()
            >>> t.tokenize("Привет, как дела?")
            ['Привет', 'как', 'дела']
        """

        # Инцииализируем список токенов
        tokens: list[str] = []
        # Проходимся по всем токенам строки
        for t, _ in self._tokenizer.pre_tokenizer.pre_tokenize_str(text):
            # re.findall вернёт все подстроки, которые полностью слова
            words: list[str] = re.findall(r'\w+', t, re.UNICODE)
            # Добавляем токен в спсиок
            tokens.extend(words)

        # Возвращаем токены
        return tokens