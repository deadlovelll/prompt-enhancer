import unittest
import httpx

from infra.clients.auth import AuthClient
from config.settings import settings


class TestAuthClientIntegration(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self) -> None:
        self._old_mode = settings.MODE

    async def asyncTearDown(self) -> None:
        settings.MODE = self._old_mode

    async def test_get_user_in_test_mode(self) -> None:
        settings.MODE = "TEST"

        client = AuthClient()
        await client.startup()

        user = await client.get("any-token")

        await client.shutdown()

        self.assertIsNotNone(user)
        self.assertIn("id", user)
        self.assertEqual(user["role"], "administrator")

    async def test_get_user_success(self) -> None:
        settings.MODE = "PROD"

        async def handler(request: httpx.Request) -> httpx.Response:
            self.assertEqual(
                request.headers.get("Authorization"),
                "Bearer valid-token",
            )
            return httpx.Response(
                status_code=200,
                json={
                    "id": "user-id",
                    "username": "admin",
                    "roles": "ROLE_ADMINISTRATOR",
                    "firstName": "John",
                    "lastName": "Doe",
                    "accessLevel": 100,
                },
            )

        transport = httpx.MockTransport(handler)

        client = AuthClient()
        client._client = httpx.AsyncClient(
            base_url="http://auth",
            transport=transport,
        )

        user = await client.get("valid-token")

        await client.shutdown()

        self.assertIsNotNone(user)
        self.assertEqual(user["id"], "user-id")

    async def test_get_user_not_authorized(self) -> None:
        settings.MODE = "PROD"

        async def handler(_: httpx.Request) -> httpx.Response:
            return httpx.Response(status_code=401)

        transport = httpx.MockTransport(handler)

        client = AuthClient()
        client._client = httpx.AsyncClient(
            base_url="http://auth",
            transport=transport,
        )

        user = await client.get("invalid-token")

        await client.shutdown()

        self.assertIsNone(user)