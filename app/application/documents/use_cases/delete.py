import deal

from application.documents.services import ChunkDeleter
from core.constants.user import UserRole
from domain.user.model import User
from domain.shared.exceptions import (
    DatabaseException, 
    UnexpectedException,
    NoSuchDocumentException,
    NotPermittedException,
)


class DeleteDocumentUseCase:
    """
    Юзкейс для удаления всех чанков, связанных с конкретным документом.

    Обеспечивает удаление данных как из векторной, так и из
    полнотекстовой базы, используя сервис `ChunkDeleter`.

    Атрибуты:
        _chunk_deleter (ChunkDeleter): Сервис для удаления всех
        связанных с документом чанков.
    """

    # Слоты для экономии памяти
    __slots__ = ("_chunk_deleter")

    def __init__(
        self,
        chunk_deleter: ChunkDeleter,
    ) -> None:
        """
        Инициализация юзкейса.

        Args:
            chunk_deleter (ChunkDeleter): Сервис для удаления всех
            связанных с документом чанков.

        """
        # Модуль для удаления всех чанков связанных с документом
        self._chunk_deleter: ChunkDeleter = chunk_deleter

    @deal.raises(
        DatabaseException,
        UnexpectedException,
        NoSuchDocumentException,
    )
    async def execute(self, user: User, document_id: int) -> None:
        """
        Удаляет все чанки, связанные с указанным документом.

        Args:
            user (User): Текущий пользователь, выполняющий операцию.
            document_id (int): Идентификатор документа, чьи 
            чанки необходимо удалить.

        Raises:
            DatabaseException: Если произошла ошибка на уровне базы
            данных при удалении.
            UnexpectedException: Если возникла непредвиденная ошибка
            при работе с базой данных.
            NoSuchDocumentException: Если документ не существует или 
            у текущего пользователя недостаточно прав
        """
        # Если у пользователя роль обычного пользователя 
        # - он не имеет права на удаление документа 
        if user.role == UserRole.USER:
            raise NotPermittedException()
        # Удаляем все чанки, связанные с документом
        # из векторной и полнотекстовых баз
        await self._chunk_deleter.delete(user, document_id)
