from typing import Annotated

from dishka.integrations.fastapi import (
    FromDishka,
    inject,
)
from fastapi import APIRouter, Query, Cookie
from fastapi_msgspec.responses import MsgSpecJSONResponse

from api.routers.base.router import BaseRouter
from core.engine.class_route import route
from core.engine.route_meta import RouterMeta
from infra.adapters.prompts import GetPromptAdapter


class LLMPromptRouter(
    BaseRouter,
    metaclass = RouterMeta,
):
    """
    Роутер для выдачи релевантной корпоративной информации с помощью 
    LLM-модели.

    Методы:
        get(adapter, prompt): Получение ответа модели на заданный 
        текстовый запрос.
    """

    def __init__(
        self,
    ) -> None:
        """
        Инициализация роутера.

        Создаёт объект APIRouter с тегом для документации 
        Swagger/OpenAPI.
        """
        super().__init__()
        self.router: APIRouter = APIRouter(
            tags=["Ответы для LLM-модели"],
        )

    @route(
        path="/",
        methods=["GET"],
    )
    @inject
    async def get(
        self,
        adapter: FromDishka[GetPromptAdapter],
        prompt: str = Query(
            default=None,
            description="Текст запроса пользователя",
        ),
        access_token: Annotated[str | None, Cookie()] = None,
    ) -> MsgSpecJSONResponse:
        """
        Эндпоинт для получения llm-промпта с релевантной информацией на 
        основе пользовательского запроса.

        **Параметры:**
        - **prompt** (строка): Текстовый запрос пользователя

        **Ответ:**
        - JSON-объект с llm-промптом.

        Пример:
        ```
        GET /?prompt=Как организовать мониторинг систем
        ```
        """
        return await adapter.get_answer(str(access_token), prompt)
