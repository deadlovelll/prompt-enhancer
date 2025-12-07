from fastapi import APIRouter, Response, Query

from api.routers.base.router import BaseRouter
from core.engine import RouterMeta
from core.engine.class_route import route
from infra.adapters.answers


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
    async def get(
        self, 
        prompt: str = Query(default=None),
    ) -> Response:
        
        return Response()
