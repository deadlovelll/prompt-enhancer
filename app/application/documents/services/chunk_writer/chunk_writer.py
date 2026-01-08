import asyncio

import deal

from application.documents.services.text_creator import TextCreator
from application.documents.services.vector_creator import VectorCreator
from domain.shared.exceptions import DatabaseException, UnexpectedException
from domain.user.model import User
from infra.db.common.repository.document_history import (
    DocumentHistoryRepository,
)


class ChunkWriter:
    """
    Сервис для одновременной записи семантических чанков документа
    в векторную и полнотекстовую базы данных.

    Использует `VectorCreator` для загрузки данных в векторную базу
    и `TextCreator` для загрузки данных в полнотекстовую базу.
    """

    # Слоты для экономии памяти
    __slots__ = ("_text_creator", "_vector_creator", "_doc_history_repo")

    def __init__(
        self,
        vector_creator: VectorCreator,
        text_creator: TextCreator,
        doc_history_repo: DocumentHistoryRepository,
    ) -> None:
        """
        Инициализация сервиса.

        Args:
            vector_creator (VectorCreator): Модуль для загрузки данных в
            векторную базу.
            text_creator (TextCreator): Модуль для загрузки данных в 
            полнотекстовую базу.
            doc_history_repo (DocumentHistoryRepository): Репозиторий 
            для создания записи о загрузке документа
        """
        # Модуль для загрузки данных в векторную базу
        self._vector_creator: VectorCreator = vector_creator
        # Модуль для загрузки данных в полнотекстовую базу
        self._text_creator: TextCreator = text_creator
        # Репозиторий для записи события о загрузке документа
        self._doc_history_repo: DocumentHistoryRepository = doc_history_repo

    @deal.raises(
        DatabaseException,
        UnexpectedException,
    )
    async def write(
        self,
        user: User,
        document_id: int,
        document_name: str,
        semantic_chunks: list[tuple[str, str]],
        access_level: int,
    ) -> None:
        """
        Одновременная запись семантических чанков документа
        в векторную и полнотекстовую базы данных.

        Args:
            user (User): Текущий пользователь, выполняющий операцию
            document_id (int): Идентификатор документа, к которому 
            относятся чанки.
            semantic_chunks (list[tuple[str, str]]): Список 
            семантических чанков в формате `(chunk_id, chunk_text)`.
            access_level (int): Уровень доступа документа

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
                    user,
                    document_id,
                    semantic_chunks,
                    access_level,
                ),
            )
            # Сохраняем чанки в полнотекстовую базу данных
            tg.create_task(
                self._text_creator.create(
                    user,
                    document_id,
                    semantic_chunks,
                    access_level,
                ),
            )
            # Сохраняем запись о загрузке документа
            tg.create_task(
                self._doc_history_repo.create(
                    user,
                    document_id,
                    document_name,
                    access_level,
                )
            )