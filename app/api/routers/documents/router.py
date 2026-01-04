from typing import Annotated

from dishka.integrations.fastapi import (
    FromDishka,
    inject,
)
from fastapi import APIRouter, Cookie, File, Query, UploadFile
from fastapi_msgspec.responses import MsgSpecJSONResponse

from api.routers.base.router import BaseRouter
from core.engine.class_route import route
from core.engine.route_meta import RouterMeta
from infra.adapters.documents import (
    CreateDocumentAdapter,
    DeleteDocumentAdapter,
    ListDocumentsAdapter,
)


class DocumentsRouter(
    BaseRouter,
    metaclass = RouterMeta,
):
    """
    HTTP-роутер для операций с документами.

    Отвечает за:
    - загрузку и создание документов;
    - привязку документа к файлу;
    - удаление документов с учётом прав доступа пользователя.

    Аутентификация:
    - выполняется по access_token, передаваемому в Cookie.

    Все бизнес-проверки (права, существование документа, валидность
    данных) выполняются на уровне use case.
    """

    def __init__(
        self,
    ) -> None:

        super().__init__()
        self.router: APIRouter = APIRouter(
            tags=["Работа с документами"],
        )

    @route(
        path="/{file_id}/",
        methods=["POST"],
    )
    @inject
    async def create(
        self,
        adapter: FromDishka[CreateDocumentAdapter],
        file_id: int,
        file: UploadFile = File(..., description="Загружаемый документ"),
        access_level: int = Query(
            ...,
            description="Уровень доустпа для присвоения документу",
        ),
        access_token: Annotated[str | None, Cookie()] = None,
    ) -> MsgSpecJSONResponse:
        """
        Создаёт новый документ в системе.

        Документ сохраняется в системе, обрабатывается и получает
        указанный уровень доступа. Операция доступна только
        аутентифицированным пользователям.

        Параметры:
        - **file_id** (int): Идентификатор файла, с которым связывается
          создаваемый документ.
        - **file** (UploadFile): Загружаемый файл документа
          (например: PDF, DOCX).
        - **access_level** (int): Уровень доступа, определяющий,
          кто может видеть и использовать документ.
        - **access_token** (Cookie | None): Токен аутентификации
          пользователя.

        Возвращает:
        - **200 OK** — документ успешно создан.
        - **400 Bad Request** — загружен пустой документ.
        - **403 Forbidden** — пользователь не аутентифицирован.
        - **500 Internal Server Error** — ошибка на стороне сервера.

        Пример запроса:
        ```
        POST /documents/42/
        Content-Type: multipart/form-data

        file=@document.pdf
        access_level=2
        ```
        """
        return await adapter.create_document(
            str(access_token),
            file,
            file_id,
            access_level,
        )

    @route(
        path="/{file_id}/",
        methods=["DELETE"],
    )
    @inject
    async def delete(
        self,
        adapter: FromDishka[DeleteDocumentAdapter],
        file_id: int,
        access_token: Annotated[str | None, Cookie()] = None,
    ) -> MsgSpecJSONResponse:
        """
        Удаляет чанки, связанные с указанным файлом.

        Удаление возможно только если:
        - пользователь аутентифицирован;
        - документ существует;
        - пользователь является владельцем документа
          или имеет административные права.

        Параметры:
        - **file_id** (int): Идентификатор файла, документ которого
          необходимо удалить.
        - **access_token** (Cookie | None): Токен аутентификации
          пользователя.

        Возвращает:
        - **200 OK** — документ успешно удалён.
        - **403 Forbidden** — документ не существует или нет прав
          на удаление.
        - **500 Internal Server Error** — ошибка базы данных
          или внутренняя ошибка сервера.

        Пример запроса:
        ```
        DELETE /documents/42/
        ```
        """
        return await adapter.delete_document(str(access_token), file_id)

    @route(
        path="/",
        methods=["GET"],
    )
    @inject
    async def list(
        self,
        adapter: FromDishka[ListDocumentsAdapter],
        access_token: Annotated[str | None, Cookie()] = None,
    ) -> MsgSpecJSONResponse:
        """
        Возвращает список загруженных документов текущего пользователя.

        Доступно только аутентифицированным пользователям. Каждый 
        документ возвращается в виде объекта презентации с полями:
        - id
        - document_id
        - document_name
        - created_at
        - created_by
        - created_by_name

        Параметры:
        - **access_token** (Cookie | None): Токен аутентификации 
        пользователя.

        Возвращает:
        - **200 OK** — список документов успешно получен.
        - **403 Forbidden** — пользователь не аутентифицирован или нет 
        прав.
        - **500 Internal Server Error** — ошибка при работе с базой 
        данных или неожиданная ошибка на сервере.

        Пример запроса:
        ```
        GET /documents/
        Cookie: access_token=<ваш_токен>
        ```
        """
        return await adapter.get_uploaded_documents(str(access_token))
