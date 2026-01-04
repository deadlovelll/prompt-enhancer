import asyncio

import deal

from domain.shared.exceptions import (
    DatabaseException,
    NoSuchDocumentException,
    UnexpectedException,
)
from domain.user.model import User
from infra.db.common.repository.document_history import (
    DocumentHistoryRepository,
)
from infra.db.text.repository.document import TextDocumentRepository
from infra.db.vector.repository.document import VectorDocumentRepository


class ChunkDeleter:
    """
    Сервис для удаления всех чанков документа из всех хранилищ.

    Обеспечивает удаление данных как из полнотекстовой базы,
    так и из векторной базы через соответствующие репозитории.

    Атрибуты:
        _text_repo (TextDocumentRepository): Репозиторий для работы с
            полнотекстовой базой.
        _vector_repo (VectorDocumentRepository): Репозиторий для работы 
        с векторной базой.
    """

    # Слоты для экономии памяти
    __slots__ = ("_text_repo", "_vector_repo", "_doc_history_repo")

    def __init__(
        self,
        text_repo: TextDocumentRepository,
        vector_repo: VectorDocumentRepository,
        doc_history_repo: DocumentHistoryRepository,
    ) -> None:
        """
        Инициализация сервиса удаления чанков.

        Args:
            text_repo (TextDocumentRepository): Репозиторий для работы с
            полнотекстовой базой.
            vector_repo (VectorDocumentRepository): Репозиторий для 
            работы с векторной базой.

        """
        # Репозиторий полнотекстовой базы
        self._text_repo: TextDocumentRepository = text_repo
        # Репозиторий векторной базы
        self._vector_repo: VectorDocumentRepository = vector_repo
        # Репозиторий журнала загрузки документов 
        self._doc_history_repo: DocumentHistoryRepository = doc_history_repo

    @deal.raises(
        DatabaseException,
        UnexpectedException,
        NoSuchDocumentException,
    )
    async def delete(
        self,
        user: User,
        document_id: int,
    ) -> None:
        """
        Удаляет все чанки документа из всех хранилищ.

        Выполняет параллельное удаление через `asyncio.TaskGroup`:
        - из полнотекстовой базы данных,
        - из векторной базы данных.

        Args:
            user (User): Текущий пользователь, производящий операцию.
            document_id (int): Идентификатор документа, чьи чанки
            необходимо удалить.

        Raises:
            DatabaseException: Если произошла ошибка на уровне базы
                данных при удалении.
            UnexpectedException: Если возникла непредвиденная ошибка
                при работе с базой данных.
            NoSuchDocumentException: Если документа не существует или 
            у пользователя недостаточно прав. 

        """
        async with asyncio.TaskGroup() as tg:
            # Удаляем чанки из векторной базы данных
            text_task = tg.create_task(
                self._text_repo.delete(user, document_id),
            )
            # Удаляем чанки из полнотекстовой базы данных
            vector_task = tg.create_task(
                self._vector_repo.delete(user, document_id),
            )
            document_history_task = tg.create_task(
                self._doc_history_repo.delete(user, document_id)
            )

        # Получаем результаты операций
        vector_delete_result: bool = vector_task.result()
        text_delete_result: bool = text_task.result()
        document_history_result: bool = document_history_task.result()

        # Если не удалены документы - значит документа
        # не существует или пользователь не имеет прав
        if (
            not vector_delete_result 
            and not text_delete_result 
            and not document_history_result
        ):
            raise NoSuchDocumentException()
