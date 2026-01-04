from uuid import uuid4

import httpx
from httpx import Response

from config.settings import settings


class AuthClient:
    """
    HTTP-клиент для взаимодействия с сервисом аутентификации.

    Класс инкапсулирует работу с внешним auth-сервисом и управляет
    жизненным циклом асинхронного HTTP-клиента (`httpx.AsyncClient`).
    Используется для получения информации о пользователе по 
    access-токену.
    """

    # Слоты для экономии памяти
    __slots__ = ("_client")

    def __init__(self) -> None:
        """
        Инициализирует клиент аутентификации.

        На данном этапе HTTP-клиент не создаётся. Его инициализация
        выполняется явно в методе `startup`.
        """
        self._client: httpx.AsyncClient | None = None

    async def startup(self) -> None:
        """
        Инициализирует асинхронный HTTP-клиент.

        Метод должен вызываться при старте приложения. Создаёт экземпляр
        `httpx.AsyncClient` с базовым URL сервиса аутентификации,
        таймаутами и лимитами соединений.
        """
        self._client: httpx.AsyncClient = httpx.AsyncClient(
            base_url=settings.AUTH_URL,
            timeout=httpx.Timeout(5.0),
            limits=httpx.Limits(
                max_connections=100,
                max_keepalive_connections=20,
            ),
        )

    async def shutdown(self) -> None:
        """
        Завершает работу HTTP-клиента.

        Метод должен вызываться при завершении приложения.
        Закрывает все открытые соединения.
        """
        if self._client is not None:
            await self._client.aclose()

    async def get(self, token: str) -> dict[str, str] | None:
        """
        Возвращает информацию о пользователе по access-токену.

        Args:
            token (str): Access-токен пользователя.

        Returns:
            dict[str, str]: Словарь с данными пользователя, полученными
            от сервиса аутентификации.

        """
        if settings.MODE == "TEST":
            data = {
                "id": str(uuid4()),
                "name": "John Doe",
                "email": "admin@email.com",
                "access_level": 100,
                "role": "administrator",
            }
            return data
        else:
            return await self._get_user(token)
        
    async def _get_user(self, token: str) -> dict[str, str] | None:
        """
        Запрашивает данные пользователя у сервиса аутентификации.

        Args:
            token (str): Access-токен пользователя.

        Returns:
            dict[str, str]: Данные пользователя.
            
        """
        response: Response = await self._client.get(
            "/api/users/me",
            headers={"Authorization": f"Bearer {token}"},
        )
        if response.status_code != 200:
            return None
        return response.json()