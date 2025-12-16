from fastapi import APIRouter, Response, UploadFile
from dishka.integrations.fastapi import (
    FromDishka,
    inject,
)

from api.routers.base.router import BaseRouter
from core.engine.class_route import route
from core.engine.route_meta import RouterMeta


class DocumentsRouter(
    BaseRouter,
    metaclass = RouterMeta,
):
    """
    Роутер для работы с документами
    """

    def __init__(
        self,
    ) -> None:

        super().__init__()
        self.router: APIRouter = APIRouter(
            tags=['Работа с документами'],
        )

    @route(
        path='/',
        methods=['POST'],
    )
    @inject
    async def create(
        self,
        file: UploadFile
    ) -> Response:

        return Response()

    @route(
        path='/{id}/',
        methods=['PATCH'],
    )
    async def update(
        self,
    ) -> Response:

        return Response()@
