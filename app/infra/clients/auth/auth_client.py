import httpx

from config.settings import settings


class AuthClient:
    
    __slots__ = ("_client")
    
    def __init__(self) -> None:
        self._client: httpx.AsyncClient | None = None

    async def startup(self) -> None:
        self._client: httpx.AsyncClient = httpx.AsyncClient(
            base_url=settings.AUTH_URL,
            timeout=httpx.Timeout(5.0),
            limits=httpx.Limits(
                max_connections=100,
                max_keepalive_connections=20,
            ),
        )

    async def shutdown(self) -> None:
        if self._client is not None:
            await self._client.aclose()
            
    async def get(self, token: str) -> dict[str, str]:
        data = {
            "id": 1,
            "name": "John Doe",
            "email": "admin@email.com",
            "access_level": 100,
            "role": "admin",
        }
        return data