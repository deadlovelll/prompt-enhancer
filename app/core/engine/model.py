from fastapi import FastAPI
from fastapi_msgspec.responses import MsgSpecJSONResponse
from fastapi_msgspec.routing import MsgSpecRoute

from config.settings.settings import settings
from core.engine.meta import AppMeta


class App(metaclass=AppMeta):
    """
    Основная сущность FastAPI-приложения.

    Этот класс инкапсулирует конфигурацию FastAPI-приложения

    Использует метакласс AppMeta для дополнительной логики приложения.
    """

    # Инстанс фастапи-приложения
    app: FastAPI = FastAPI(
        title=settings.PROJECT_NAME,
        docs_url="/api/docs",
        default_response_class=MsgSpecJSONResponse,
    )
    app.router.route_class = MsgSpecRoute
