from fastapi_msgspec.responses import MsgSpecJSONResponse

from application.prompts.use_cases import GetAnswerUseCase
from domain.user.model import User
from domain.shared.exceptions import (
    DatabaseException,
    NoRelevantDataException,
    UnexpectedException,
    NotAuthenticatedException,
)
from infra.auth import UserAuthenticator


class GetPromptAdapter:
    """
    Адаптер HTTP-слоя для получения llm-промпта на текстовый запрос.

    Отвечает за:
    - вызов прикладного use case;
    - преобразование доменных моделей в DTO слоя представления;
    - формирование HTTP-ответа в формате JSON;
    - обработку доменных и непредвиденных ошибок.
    """

    __slots__ = ("_use_case", "_user_authenticator")

    def __init__(
        self,
        use_case: GetAnswerUseCase,
        user_authenticator: UserAuthenticator,
    ) -> None:
        """
        Инициализирует адаптер получения ответа.

        Args:
            use_case (GetAnswerUseCase): Use case для получения
                релевантных документов по запросу.

        """
        self._use_case: GetAnswerUseCase = use_case
        self._user_authenticator: UserAuthenticator = user_authenticator

    async def get_answer(
        self,
        access_token: str,
        prompt: str,
    ) -> MsgSpecJSONResponse:
        """
        Обрабатывает текстовый запрос и возвращает HTTP-ответ.

        Выполняет:
        - получение релевантных документов через use case;
        - преобразование документов в DTO;
        - формирование JSON-ответа;
        - обработку ошибок приложения.

        Args:
            prompt (str): Текстовый запрос пользователя.

        Returns:
            MsgSpecJSONResponse: HTTP-ответ с результатами поиска
            или сообщением об ошибке.

        """
        try:
            # Аутентифицируем текущего пользователя
            user: User = await self._user_authenticator.authenticate(
                access_token,
            )
            # Получаем промпт, для последующей передачи llm
            llm_prompt: str = await self._use_case.execute(
                user,
                prompt,
            )
            # Генерирум ответ
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content={'llm_prompt': llm_prompt},
                status_code=200,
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

        # Отлавливаем ошибки базы данных
        except DatabaseException:
            # Формируем сообщение в случае доменной ошибки
            result: str = "Ошибка запроса, попробуйте позже"
            # Формиурем ответ
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=result,
                status_code=500,
            )

        # Отлавливаем ошибки, связанные с
        # отсутствием релевантной информации
        except NoRelevantDataException:
            # Формируем сообщение в случае доменной ошибки
            result: str = "Не найдено релевантной информации"
            # Формиурем ответ
            response: MsgSpecJSONResponse = MsgSpecJSONResponse(
                content=result,
                status_code=404,
            )

        # Отлавливаем неождианные ошибки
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
