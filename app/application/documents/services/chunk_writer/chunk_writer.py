import asyncio

import deal

from application.documents.services.text_creator import TextCreator
from application.documents.services.vector_creator import VectorCreator
from domain.shared.exceptions import DatabaseException, UnexpectedException


class ChunkWriter:
    """
    Сервис для одновременной записи семантических чанков документа
    в векторную и полнотекстовую базы данных.

    Использует `VectorCreator` для загрузки данных в векторную базу
    и `TextCreator` для загрузки данных в полнотекстовую базу.
    """

    # Слоты для экономии памяти
    __slots__ = ("_text_creator", "_vector_creator")

    def __init__(
        self,
        vector_creator: VectorCreator,
        text_creator: TextCreator,
    ) -> None:
        """
        Инициализация сервиса.

        Args:
            vector_creator (VectorCreator): Модуль для загрузки данных в
            векторную базу.
            text_creator (TextCreator): Модуль для загрузки данных в 
            полнотекстовую базу.

        """
        # Модуль для загрузки данных в векторную базу
        self._vector_creator: VectorCreator = vector_creator
        # Модуль для загрузки данных в полнотекстовую базу
        self._text_creator: TextCreator = text_creator

    @deal.raises(
        DatabaseException,
        UnexpectedException,
    )
    async def write(
        self,
        document_id: int,
        semantic_chunks: list[tuple[str, str]],
    ) -> None:
        """
        Одновременная запись семантических чанков документа
        в векторную и полнотекстовую базы данных.

        Args:
            document_id (int): Идентификатор документа, к которому 
            относятся чанки.
            semantic_chunks (list[tuple[str, str]]): Список 
            семантических чанков в формате `(chunk_id, chunk_text)`.

        Returns:
            None

        Raises:
            DatabaseException: В случае ошибки при записи в любую из баз
            данных.
            UnexpectedException: В случае неожиданной ошибки при 
            обработке данных.

        """
        async with asyncio.TaskGroup() as tg:
            # Сохраняем чанки в векторную базу данных
            tg.create_task(
                self._vector_creator.create(
                    document_id,
                    semantic_chunks,
                ),
            )
            # Сохраняем чанки в полнотекстовую базу данных
            tg.create_task(
                self._text_creator.create(
                    document_id,
                    semantic_chunks,
                ),
            )
