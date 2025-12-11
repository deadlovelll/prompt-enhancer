from dishka.integrations.fastapi import (
    FromDishka,
    inject,
)
from fastapi import APIRouter, Query
from fastapi_msgspec.responses import MsgSpecJSONResponse

from api.routers.base.router import BaseRouter
from core.engine.class_route import route
from core.engine.route_meta import RouterMeta
from infra.adapters.answers import GetAnswerAdapter


class LLMAnswerRouter(
    BaseRouter,
    metaclass = RouterMeta,
):
    """
    Роутер для выдачи релевантной корпоративной информации
    LLM-модели
    """

    def __init__(
        self,
    ) -> None:

        super().__init__()
        self.router: APIRouter = APIRouter(
            tags=['Ответы для LLM-модели'],
        )

    @route(
        path='/',
        methods=['GET'],
    )
    @inject
    async def get(
        self,
        adapter: FromDishka[GetAnswerAdapter],
        prompt: str = Query(default=None),
    ) -> MsgSpecJSONResponse:

        return await adapter.get_answer(prompt)
