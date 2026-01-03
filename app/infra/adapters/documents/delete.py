from fastapi_msgspec.responses import MsgSpecJSONResponse

from application.documents.use_cases import DeleteDocumentUseCase
from domain.user.model import User
from domain.shared.exceptions import (
    DatabaseException,
    UnexpectedException,
)
from infra.auth import UserAuthenticator


class DeleteDocumentAdapter:

    # Слоты для экономии памяти
    __slots__ = ("_use_case", "_user_authenticator")

    def __init__(
        self,
        use_case: DeleteDocumentUseCase,
        user_authenticator: UserAuthenticator,
    ) -> None:
        """
        Инициализирует адаптер удаления документа.

        Args:
            use_case (DeleteDocumentUseCase): Use case для удаления 
            документа в системе.
            user_authenticator (UserAuthenticator): Модуль для 
            аутентификации текущего пользователя
        """
        # Юзкейс для удаления документа в системе
        self._use_case: DeleteDocumentUseCase = use_case
        # Модуль для аутентификации текущего пользователя
        self._user_authenticator: UserAuthenticator = user_authenticator

    async def delete_document(
        self,
        access_token: str,
        document_id: int,
    ) -> MsgSpecJSONResponse:

        try:
            # Аутентифицируем текущего пользователя
            user: User = await self._user_authenticator.authenticate(
                access_token,
            )
            # Удаляем документ из баз данных
            await self._use_case.execute(user, document_id)
            # Формируем сообщение о успешном удалении
            result: str = "Документ успешно удален"
            # Генерирум ответ
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=result,
                status_code=200,
            )

        # Отлавливаем ошибки, связанные с базой данных
        except DatabaseException:
            # Формируем сообщение в случае доменной ошибки
            result: str = "Ошибка запроса, попробуйте позже"
            # Формиурем ответ
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=result,
                status_code=500,
            )

        # Отлавливаем неожиданные ошибки
        except UnexpectedException:
            # Формируем сообщение в случае неожиданной ошибки
            result: str = "Что то произошло не так при исполнении запроса"
            # Формиурем ответ
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=result,
                status_code=500,
            )

        # Возвращаем ответ
        return response
