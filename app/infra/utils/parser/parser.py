import asyncio
from asyncio import AbstractEventLoop
from concurrent.futures import InterpreterPoolExecutor

from extractous import Extractor

from domain.document.model import Document


class Parser:
    """
    Класс для парсинга документов с использованием Extractous.

    Позволяет обрабатывать файлы, переданные через эндпоинт, 
    в отдельном интерпретаторе (процессе) для неблокирующего выполнения.
    """
    
    # Слоты для экономии памяти
    __slots__ = ('_extractor')
    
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
        
    async def parse(
        self,
        document: Document, 
    ) -> str:
        """
        Асинхронно парсит документ, переданный через UploadFile.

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
        # Получаем текущий эвент-луп
        loop: AbstractEventLoop = asyncio.get_running_loop()
        # Создаем пул субинтепритаторов
        executor: InterpreterPoolExecutor = InterpreterPoolExecutor(
            max_workers=1,
        )
        # Получаем содержимое документа
        content: str = await loop.run_in_executor(
            executor,
            self._process_file,
            file_bytes,
        )
        # Возвращаем результат
        return content
        
    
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
        # Кастим байты в bytearray
        buffer = bytearray(file_bytes)
        # Производим парсинг документа
        content, metadata = self._extractor.extract_bytes_to_string(buffer)
        # Возвращаем результат
        return content