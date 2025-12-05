from fastapi import FastAPI
from fastapi.responses import ORJSONResponse

from core.engine.meta import AppMeta
from config.settings.settings import settings

class App(metaclass = AppMeta):
    
    '''
    Основная сущность FastAPI-приложения.

    Этот класс инкапсулирует конфигурацию FastAPI-приложения

    Использует метакласс AppMeta для дополнительной логики приложения.
    '''
    
    app = FastAPI(
        title=settings.PROJECT_NAME,
        docs_url='/api/docs',
        default_response_class=ORJSONResponse,
    )