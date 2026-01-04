from fastapi_msgspec.responses import MsgSpecJSONResponse

from application.document_uploads.use_cases import ListDocumentUploadsUseCase
from application.document_uploads.dto import DocumentUploadDTO
from domain.document_uploads.model import DocumentUpload
from domain.shared.exceptions import (
    DatabaseException,
    NotAuthenticatedException,
    NotPermittedException,
    UnexpectedException,
)
from domain.user.model import User
from infra.auth import UserAuthenticator
from infra.utils import ObjectMapper


class ListDocumentsAdapter:
    """
    Адаптер для получения загруженных пользователем документов.

    Инкапсулирует взаимодействие между HTTP-интерфейсом и юзкейсом
    ListDocumentUploadsUseCase. Отвечает за:
    - аутентификацию пользователя по токену;
    - вызов юзкейса для получения списка документов;
    - маппинг доменных объектов в DTO для передачи через API;
    - формирование ответа MsgSpecJSONResponse с соответствующим 
    статусом.
    """

    # Слоты для экономии памяти
    __slots__ = ("_use_case", "_user_authenticator", "_object_mapper")

    def __init__(
        self,
        use_case: ListDocumentUploadsUseCase,
        user_authenticator: UserAuthenticator,
        object_mapper: ObjectMapper,
    ) -> None:
        """
        Инициализация адаптера.

        Args:
            use_case (ListDocumentUploadsUseCase): Юзкейс для получения 
            документов.
            user_authenticator (UserAuthenticator): Сервис 
            аутентификации пользователя.
            object_mapper (ObjectMapper): Сервис маппинга доменных 
            объектов в DTO.
        """
        # Юзкейс для получения загруженных документов
        self._use_case: ListDocumentUploadsUseCase = use_case
        # Модуль для аутентификации текущего пользователя
        self._user_authenticator: UserAuthenticator = user_authenticator
        # Маппер обьектов
        self._object_mapper: ObjectMapper = object_mapper

    async def get_uploaded_documents(
        self,
        access_token: str,
    ) -> MsgSpecJSONResponse:
        """
        Получает список загруженных документов для аутентифицированного 
        пользователя.

        Пошаговая логика:
        1. Аутентификация пользователя по access_token.
        2. Вызов юзкейса для получения списка DocumentUpload.
        3. Маппинг каждого доменного объекта в DTO (DocumentUploadDTO).
        4. Формирование HTTP-ответа с результатом или обработка ошибок.

        Args:
            access_token (str): Токен доступа пользователя.

        Returns:
            MsgSpecJSONResponse: Ответ с JSON-контентом:
                - При успешном выполнении: список DocumentUploadDTO, 
                статус 200.
                - При ошибках:
                    * NotPermittedException → статус 403, сообщение о 
                    правах.
                    * NotAuthenticatedException → статус 403, сообщение 
                    о необходимости аутентификации.
                    * DatabaseException → статус 500, сообщение об 
                    ошибке базы данных.
                    * UnexpectedException → статус 500, сообщение о 
                    непредвиденной ошибке.
        """ 
        try:
            # Аутентифицируем текущего пользователя
            user: User = await self._user_authenticator.authenticate(
                access_token,
            )
            # Получаем список загруженных документов
            uploaded_documents: list[DocumentUpload] = (
                await self._use_case.execute(user)
            )
            # Создаем список обьектов презентации
            presentation_documents: list[DocumentUploadDTO] = []
            for document in uploaded_documents:
                # Мапим доменный обьект в презентацию
                presentation_document: DocumentUploadDTO = (
                    self._object_mapper.map_to_presentation(
                        document,
                        DocumentUploadDTO,
                    )
                )
                # Добавляем обьект презентации в список
                presentation_documents.append(presentation_document)

            # Генерирум ответ
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=presentation_documents,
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
