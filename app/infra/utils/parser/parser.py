import re
from re import Pattern

import fitz
from fitz import Document

from domain.documents.model import Document


class Parser:
    """
    Класс для асинхронного парсинга документов.

    Использует PyMuPDF (fitz) для извлечения текста из PDF-файлов.
    Выполняет очистку текста от лишних пробелов и переносов строк,
    возвращая готовый к обработке контент.

    Атрибуты:
        _NEWLINES_RE (Pattern): Регулярное выражение для поиска 
        переносов строк и табуляций.
        _MULTISPACE_RE (Pattern): Регулярное выражение для поиска
        последовательностей пробелов.

    Методы:
        parse(document: Document) -> str: Извлекает текст из документа 
        с очисткой.
        _process_file(file_bytes: bytes) -> str: Извлекает текст из 
        байтов файла.
    """

    _NEWLINES_RE: Pattern = re.compile(r"[\r\n\t]+")
    _MULTISPACE_RE: Pattern = re.compile(r"\s+")

    async def parse(
        self,
        document: Document,
    ) -> str:
        """
        Извлекает текст из документа.

        Считывает содержимое документа в память и обрабатывает его.
        Текст очищается от лишних переносов строк и пробелов.

        Args:
            document (Document): Доменный объект документа, содержащий
            байты файла для парсинга.

        Returns:
            str: Очищенный текст документа, готовый к дальнейшей
            обработке.

        """
        # Получаем байты файла
        file_bytes: bytes = document.content
        # Получаем содержимое документа
        content: str = self._process_file(file_bytes)
        # Применяем регулярное выражение для новых строчек
        content: str = self._NEWLINES_RE.sub(" ", content)
        # Применяем регулярное выражение для лишних пробелов
        content: str = self._MULTISPACE_RE.sub(" ", content)
        # Убираем лишние пробелы
        content: str = content.strip()
        # Возвращаем результат
        return content

    def _process_file(self, file_bytes: bytes) -> str:
        """
        Извлекает текст из байтов PDF-файла.

        Конвертирует байты в bytearray и использует PyMuPDF для
        чтения страниц. Текст каждой страницы объединяется в одну
        строку.

        Args:
            file_bytes (bytes): Содержимое документа в виде байтов.

        Returns:
            str: Объединённый текст всех страниц PDF-документа.

        """
        # extractor: Extractor = Extractor()
        # Кастим байты в bytearray
        buffer: bytearray = bytearray(file_bytes)
        doc: Document = fitz.open(stream=buffer, filetype="pdf")
        # Производим парсинг документа
        content: str = " ".join(page.get_text() for page in doc)
        # Возвращаем результат
        return content
