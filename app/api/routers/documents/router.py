from fastapi import APIRouter, UploadFile
from fastapi_msgspec.responses import MsgSpecJSONResponse
from dishka.integrations.fastapi import (
    FromDishka,
    inject,
)

from api.routers.base.router import BaseRouter
from core.engine.class_route import route
from core.engine.route_meta import RouterMeta
from infra.adapters.documents import CreateDocumentAdapter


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
        path='/{id}/',
        methods=['POST'],
    )
    @inject
    async def create(
        self,
        file_id: int,
        file: UploadFile,
        adapter: FromDishka[CreateDocumentAdapter],
    ) -> MsgSpecJSONResponse:

        return await adapter.create_document(file, file_id)

    @route(
        path='/{id}/',
        methods=['PATCH'],
    )
    async def update(
        self,
    ) -> MsgSpecJSONResponse:

        return MsgSpecJSONResponse(content="mock")
