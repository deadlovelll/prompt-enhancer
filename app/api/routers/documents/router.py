from typing import Annotated

from dishka.integrations.fastapi import (
    FromDishka,
    inject,
)
from fastapi import APIRouter, File, Query, UploadFile, Cookie, Request
from fastapi_msgspec.responses import MsgSpecJSONResponse

from api.routers.base.router import BaseRouter
from core.engine.class_route import route
from core.engine.route_meta import RouterMeta
from infra.adapters.documents import (
    CreateDocumentAdapter,
    DeleteDocumentAdapter,
)


class DocumentsRouter(
    BaseRouter,
    metaclass = RouterMeta,
):
    """
    Роутер для работы с документами.

    Методы:
        create(adapter, file_id, file): Создание нового документа.
        update(): Обновление существующего документа.
    """

    def __init__(
        self,
    ) -> None:

        super().__init__()
        self.router: APIRouter = APIRouter(
            tags=["Работа с документами"],
        )

    @route(
        path="/{id}/",
        methods=["POST"],
    )
    @inject
    async def create(
        self,
        adapter: FromDishka[CreateDocumentAdapter],
        file_id: int = Query(
            ...,
            description="ID файла для связки с документом",
        ),
        file: UploadFile = File(..., description="Загружаемый документ"),
        access_level: int = Query(
            ...,
            description="Уровень доустпа для присвоения документу",
        ),
        access_token: Annotated[str | None, Cookie()] = None,
    ) -> MsgSpecJSONResponse:
        """
        Эндпоинт для создания документа и привязки его к указанному 
        файлу.

        **Параметры:**
        - **file_id** (int): Идентификатор файла, с которым связывается 
        документ.
        - **file** (UploadFile): Загружаемый документ (PDF, DOCX и др.).

        **Ответ:**
        - JSON-объект с результатом сохранения документа, включая его 
        ID и статус.

        Пример запроса:
        ```
        POST /documents/42/
        Content-Type: multipart/form-data
        file=@document.pdf
        ```
        """
        return await adapter.create_document(
            str(access_token), 
            file, 
            file_id,
            access_level
        )

    @route(
        path="/{document_id}/",
        methods=["DELETE"],
    )
    @inject
    async def delete(
        self,
        adapter: FromDishka[DeleteDocumentAdapter],
        document_id: int,
        access_token: Annotated[str | None, Cookie()] = None,
    ) -> MsgSpecJSONResponse:
        """
        Эндпоинт для удаления документа по его идентификатору.

        **Параметры:**
        - **document_id** (int): Идентификатор документа, который 
          необходимо удалить из системы.

        **Ответ:**
        - JSON-объект с результатом операции удаления, включая статус 
          выполнения и, при необходимости, сообщение об ошибке.

        Пример запроса:
        ```
        DELETE /documents/42/
        ```
        """
        return await adapter.delete_document(str(access_token), document_id)

    @route(
        path="/",
        methods=["GET"],
    )
    @inject
    async def list(
        self,
        adapter: FromDishka[CreateDocumentAdapter],
    ) -> MsgSpecJSONResponse:

        pass
