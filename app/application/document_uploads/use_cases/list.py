import deal

from core.constants.user import UserRole
from domain.user.model import User
from domain.shared.exceptions import (
    DatabaseException, 
    UnexpectedException,
    NotPermittedException,
)
from domain.document_uploads.model import DocumentUpload
from infra.db.common.repository.document_history import (
    DocumentHistoryRepository,
)


class ListDocumentUploadsUseCase:
    """
    Юзкейс для получения списка истории загрузки документов.

    Использует репозиторий DocumentHistoryRepository для получения
    данных о загруженных документах. Ограничивает доступ обычных
    пользователей и допускает операции только для администраторов.

    Атрибуты:
        _repo (DocumentHistoryRepository): Репозиторий для работы с
            историей документов.
    """
    
    # Слоты для экономии памяти 
    __slots__ = ("_repo")
    
    def __init__(
        self,
        repo: DocumentHistoryRepository
    ) -> None:
        """
        Инициализация юзкейса.

        Args:
            repo (DocumentHistoryRepository): Репозиторий для работы с
            историей документов.
        """
        # Репозиторий для получения истории загрузок
        self._repo: DocumentHistoryRepository = repo
    
    @deal.raises(
        DatabaseException,
        UnexpectedException,
        NotPermittedException,
    )
    async def execute(self, user: User) -> list[DocumentUpload]:
        """
        Возвращает список загруженных документов для указанного 
        пользователя.

        Проводит проверку роли пользователя:
        - Администратор: может получить список всех документов.
        - Обычный пользователь: вызовет NotPermittedException.

        Args:
            user (User): Пользователь, для которого выполняется запрос.

        Returns:
            list[DocumentUpload]: Список объектов DocumentUpload, 
            представляющих документы пользователя.

        Raises:
            NotPermittedException: Если роль пользователя обычная USER.
            DatabaseException: Если произошла ошибка на уровне базы 
            данных.
            UnexpectedException: Если возникла непредвиденная ошибка.
        """
        # Обычный пользователь не имеет права 
        # получать историю загруженных документов
        if user.role == UserRole.USER:
            raise NotPermittedException()
        # Получаем список загруженных документов
        document_uploads: list[DocumentUpload] = await self._repo.get_list(
            user,
        )
        # Возвращаем результат
        return document_uploads