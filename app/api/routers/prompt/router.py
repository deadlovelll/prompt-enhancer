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
    HTTP-роутер для получения LLM-промпта с релевантной корпоративной
    информацией на основе пользовательского запроса.

    Роутер регистрирует эндпоинты, обеспечивающие проксирование запросов
    к прикладному слою, отвечающему за формирование LLM-промптов.
    """

    def __init__(
        self,
    ) -> None:
        """
        Инициализирует роутер и создаёт экземпляр ``APIRouter``.

        Роутер используется для регистрации эндпоинтов в FastAPI и
        маркируется тегом для отображения в Swagger/OpenAPI 
        документации.
        """
        super().__init__()
        self.router: APIRouter = APIRouter(
            tags=["Промпты для LLM-Модели"],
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
            ...,
            description="Текст запроса пользователя",
        ),
        access_token: Annotated[str | None, Cookie()] = None,
    ) -> MsgSpecJSONResponse:
        """
        Возвращает LLM-промпт с релевантной корпоративной информацией.

        Эндпоинт принимает текстовый запрос пользователя и на его основе
        формирует промпт для LLM-модели, используя прикладной адаптер.

        Параметры:
            adapter:
                Адаптер прикладного слоя, инкапсулирующий логику 
                получения и агрегации данных для формирования 
                LLM-промпта.
            prompt:
                Текстовый запрос пользователя, на основе которого
                формируется LLM-промпт. Может быть ``None``.
            access_token:
                Токен доступа пользователя, извлекаемый из HTTP-cookie.
                Может отсутствовать.

        Возвращает:
            MsgSpecJSONResponse:
                JSON-ответ с сформированным LLM-промптом.

        Пример запроса:
            GET /?prompt=Как организовать мониторинг систем
        """
        return await adapter.get_answer(str(access_token), prompt)
