from fastapi import UploadFile
from fastapi_msgspec.responses import MsgSpecJSONResponse

from application.documents.use_cases import CreateDocumentUseCase
from domain.user.model import User
from domain.documents.model import Document
from domain.shared.exceptions import (
    DatabaseException,
    EmptyDocumentException,
    UnexpectedException,
    NotAuthenticatedException,
    NotPermittedException,
)
from infra.utils import FileMapper
from infra.auth import UserAuthenticator


class CreateDocumentAdapter:
    """
    HTTP-адаптер для создания документа.

    Класс отвечает за:
    - аутентификацию пользователя по access-токену;
    - преобразование загруженного файла в доменную модель документа;
    - вызов доменного use case создания документа;
    - преобразование доменных и инфраструктурных исключений
      в HTTP-ответы.

    Используется на уровне API (FastAPI) и не содержит
    бизнес-логики.
    """

    # Слоты для экономии памяти
    __slots__ = ("_file_mapper", "_use_case", "_user_authenticator")

    def __init__(
        self,
        use_case: CreateDocumentUseCase,
        file_mapper: FileMapper,
        user_authenticator: UserAuthenticator
    ) -> None:
        """
        Инициализирует адаптер получения ответа.

        Args:
            use_case (CreateDocumentUseCase): Use case для создания 
            документа в системе.
            file_mapper (fileMapper): Маппер для преобразования
            файла в доменную модель.
            user_authenticator (UserAuthenticator): Модуль для 
            аутентификации текущего пользователя
        """
        # Юзкейс для создания документа в системе
        self._use_case: CreateDocumentUseCase = use_case
        # Маппер обьектов
        self._file_mapper: FileMapper = file_mapper
        # Модуль для аутентификации текущего пользователя
        self._user_authenticator: UserAuthenticator = user_authenticator

    async def create_document(
        self,
        access_token: str,
        file: UploadFile,
        file_id: int,
        access_level: int,
    ) -> MsgSpecJSONResponse:
        """
        Обрабатывает HTTP-запрос на создание документа.

        Последовательность выполнения:
        1. Аутентифицирует пользователя по access-токену.
        2. Преобразует загруженный файл в доменную модель Document.
        3. Запускает доменный use case создания документа.
        4. Преобразует возможные исключения в HTTP-ответ.

        Args:
            access_token (str):
                Токен доступа пользователя (обычно из cookie).
            file (UploadFile):
                Загруженный файл документа.
            file_id (int):
                Идентификатор файла, с которым связывается документ.
            access_level (int):
                Уровень доступа к создаваемому документу.

        Returns:
            MsgSpecJSONResponse:
                HTTP-ответ с результатом операции.

        HTTP-статусы:
            - 200: документ успешно создан;
            - 400: документ пустой или некорректный;
            - 403: пользователь не аутентифицирован;
            - 500: ошибка базы данных или неожиданная ошибка.
        """
        try:
            # Аутентифицируем текущего пользователя
            user: User = await self._user_authenticator.authenticate(
                access_token,
            )
            # Мапим техническую модель в доменную
            document: Document = await self._file_mapper.map(file, file_id)
            # Получаем релевантные документы
            await self._use_case.execute(user, document, access_level)
            # Формируем сообщение о успешной загрузке
            result: str = "Документ успешно загружен"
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

        # Отлавливаем ошибки, связанные с базой данных
        except DatabaseException:
            # Формируем сообщение в случае доменной ошибки
            result: str = "Ошибка запроса, попробуйте позже"
            # Формиурем ответ
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=result,
                status_code=500,
            )

        # Отлавливаем ошибки, связанные с загрузкой пустого документа
        except EmptyDocumentException:
            # Формируем сообщение в случае доменной ошибки
            result: str = "Пустой документ"
            # Формиурем ответ
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=result,
                status_code=400,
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
