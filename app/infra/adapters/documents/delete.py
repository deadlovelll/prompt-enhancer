from fastapi_msgspec.responses import MsgSpecJSONResponse

from application.documents.use_cases import DeleteDocumentUseCase
from domain.user.model import User
from domain.shared.exceptions import (
    DatabaseException,
    UnexpectedException,
    NoSuchDocumentException,
    NotAuthenticatedException,
    NotPermittedException,
)
from infra.auth import UserAuthenticator


class DeleteDocumentAdapter:
    """
    HTTP-адаптер для удаления документа.

    Класс отвечает за:
    - аутентификацию пользователя по access-токену;
    - вызов доменного use case удаления документа;
    - преобразование доменных и инфраструктурных исключений
      в HTTP-ответы.

    Используется на уровне API (FastAPI) и не содержит
    бизнес-логики.
    """
    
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
        """
        Обрабатывает HTTP-запрос на удаление документа.

        Последовательность выполнения:
        1. Аутентифицирует пользователя по access-токену.
        2. Запускает use case удаления документа.
        3. Преобразует возможные исключения в HTTP-ответ.

        Args:
            access_token (str):
                Токен доступа пользователя (обычно из cookie).
            document_id (int):
                Идентификатор удаляемого документа.

        Returns:
            MsgSpecJSONResponse:
                HTTP-ответ с результатом операции.

        HTTP-статусы:
            - 200: документ успешно удалён;
            - 403: пользователь не аутентифицирован
              или не имеет прав / документ не существует;
            - 500: ошибка базы данных или неожиданная ошибка.
        """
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
            
        # Отлавливаем ошибки, связанные с недостачей 
        # прав у пользователя
        except NotPermittedException:
            # Формируем сообщение в случае доменной ошибки
            result: str = "У Вас нет прав на выполнение этого действия"
            # Формиурем ответ
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=result,
                status_code=403,
            )
            
        # Отлавливаем ошибки связанные с аутентификацией пользователя
        except NotAuthenticatedException:
            # Формируем сообщение в случае доменной ошибки
            result: str = "Пользователь не аутентифицирован"
            # Формиурем ответ
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=result,
                status_code=403,
            )

        # Отлавливаем ошибки, связанные с несуществующим 
        # документом или отсутствием прав 
        except NoSuchDocumentException:
            # Формируем сообщение в случае доменной ошибки
            result: str = (
                "Документ не существует, или у вас нет "
                "прав на выполнение этого действия"
            )
            # Формиурем ответ
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=result,
                status_code=403,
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
