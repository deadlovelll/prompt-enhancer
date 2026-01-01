from fastapi import UploadFile

from domain.documents.model import Document
from infra.utils.object_mapper import ObjectMapper


class FileMapper:
    """
    Сервис для преобразования загруженного файла (UploadFile) в объект 
    Document с помощью ObjectMapper.

    Особенности:
        - Асинхронное чтение файла через UploadFile.read().
        - Использует ObjectMapper для преобразования "сырых" данных в 
        модель.
    """

    # Слоты для экономии памяти
    __slots__ = ("_object_mapper")

    def __init__(
        self,
        object_mapper: ObjectMapper,
    ) -> None:
        """
        Инициализация FileMapper.

        Args:
            object_mapper (ObjectMapper): Сервис для маппинга словаря в 
            объектную модель.

        """
        # Мапппер
        self._object_mapper: ObjectMapper = object_mapper

    async def map(
        self,
        file: UploadFile,
        file_id: int,
    ) -> Document:
        """
        Преобразует загруженный файл в объект Document.

        Args:
            file (UploadFile): Загруженный файл (FastAPI UploadFile).
            file_id (int): Идентификатор файла.

        Returns:
            Document: Экземпляр модели Document, содержащий данные 
            файла.

        """
        # Читаем содержимое файла
        upload_file: bytes = await file.read()
        # Дампим данные в словарь
        raw_document: dict[str, int | str | bytes | None] = {
            "id": file_id,
            "name": file.filename,
            "content": upload_file,
            "content_type": file.content_type,
        }
        # Маппим сырые данные в доменную модель
        document: Document = self._object_mapper.map_from_raw(
            raw_document,
            Document,
        )
        # Возвращаем результат
        return document
