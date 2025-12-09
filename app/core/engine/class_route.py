from collections.abc import Callable

from fastapi_msgspec.responses import MsgSpecJSONResponse


def route(
    path: str,
    methods: list[str],
) -> Callable:
    """
    Декоратор для добавления в функцию поля `_route_info`.

    Это поле используется для сбора информации о конкретной реализации 
    API эндпоинта, что позволяет корректно зарегистрировать 
    маршрутизаторы в `BaseRouter`.

    Args:
        path (str): Относительный путь (URI) к эндпоинту.
        methods (list[str]): Список используемых HTTP-методов 
            (например, ['GET', 'POST']).
        status_code (Optional[int]): Ожидаемый HTTP-статус код ответа.
            По умолчанию None.
        description (Optional[str]): Краткое описание функционала
            эндпоинта. По умолчанию None.
        response_model (Optional[Any]): Модель (например, Pydantic),
            по которой будут структурированы данные ответа
            от эндпоинта. По умолчанию None.
    
    Returns:
        Callable: Замыкание (closure) обертываемой функции.

    """
    def decorator(func: Callable):
        """
        Внутренний декоратор, добавляющий информацию о маршруте к 
        функции.
        """
        func._route_info = {
            'path': path,
            'methods': methods,
            'response_model': MsgSpecJSONResponse,
        }
        return func
    return decorator
