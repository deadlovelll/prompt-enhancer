import re
from re import Pattern

import fitz
import deal
from extractous import Extractor

from domain.document.model import Document
from domain.shared.exceptions import EmptyDocumentException


class Parser:
    """
    Класс для парсинга документов с использованием Extractous.

    Позволяет обрабатывать файлы, переданные через эндпоинт, 
    в отдельном интерпретаторе (процессе) для неблокирующего выполнения.
    """

    # Слоты для экономии памяти
    __slots__ = ("_extractor")

    _NEWLINES_RE: Pattern = re.compile(r"[\r\n\t]+")
    _MULTISPACE_RE: Pattern = re.compile(r"\s{2,}")

    def __init__(
        self,
    ) -> None:
        """
        Инициализирует экземпляр Parser и создаёт Extractor.

        Extractor используется для извлечения текста и метаданных из 
        файлов различных форматов (PDF, DOCX, HTML и др.).
        """
        # Парсер документов
        self._extractor: Extractor = Extractor()

    @deal.raises(
        EmptyDocumentException,
    )
    async def parse(
        self,
        document: Document,
    ) -> str:
        """
        Парсит документ, переданный через UploadFile.

        Файл читается в память, а парсинг выполняется в отдельном 
        процессе через nterpreterPoolExecutor, чтобы не блокировать 
        основной event loop.

        Args:
            file (Document): Загружаемый файл.

        Returns:
            str: Извлечённый текст документа.

        """
        # Получаем байты файла
        file_bytes: bytes = document.content
        # Получаем содержимое документа
        content: str = self._process_file(file_bytes)
        # Применяем регулярное выражение для новых строчек
        content = self._NEWLINES_RE.sub(" ", content)
        # Применяем регулярное выражение для лишних пробелов
        content = self._MULTISPACE_RE.sub(" ", content)
        # Возвращаем результат
        return content

    @deal.raises(
        EmptyDocumentException,
    )
    def _process_file(self, file_bytes: bytes) -> str:
        """
        Синхронно обрабатывает байты файла через Extractor.

        Конвертирует байты в bytearray и передаёт в 
        extract_bytes_to_string для получения текста и метаданных.

        Args:
            file_bytes (bytes): Содержимое файла в виде байтов.

        Returns:
            str: Извлечённый текст из документа.

        """
        # extractor: Extractor = Extractor()
        # Кастим байты в bytearray
        buffer: bytearray = bytearray(file_bytes)
        doc = fitz.open(stream=buffer, filetype="pdf")
        # Производим парсинг документа
        content = " ".join(page.get_text() for page in doc)
        if not content:
            raise EmptyDocumentException()
        # Возвращаем результат
        return content
