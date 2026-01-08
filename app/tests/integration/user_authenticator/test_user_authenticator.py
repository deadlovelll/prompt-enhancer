import unittest
import httpx

from config.settings import settings
from core.constants.user import UserRole
from domain.shared.exceptions import NotAuthenticatedException
from domain.user.model import User
from infra.clients.auth import AuthClient
from infra.auth import UserAuthenticator
from infra.utils import ObjectMapper


class TestUserAuthenticatorIntegration(unittest.IsolatedAsyncioTestCase):
    
    async def asyncSetUp(self) -> None:
        self._old_mode = settings.MODE
        self.mapper = ObjectMapper()

    async def asyncTearDown(self) -> None:
        settings.MODE = self._old_mode

    async def test_authenticate_without_token(self) -> None:
        auth_client = AuthClient()
        authenticator = UserAuthenticator(self.mapper, auth_client)

        with self.assertRaises(NotAuthenticatedException):
            await authenticator.authenticate("")

    async def test_authenticate_in_test_mode(self) -> None:
        settings.MODE = "TEST"

        auth_client = AuthClient()
        await auth_client.startup()

        authenticator = UserAuthenticator(self.mapper, auth_client)

        user = await authenticator.authenticate("test-token")

        await auth_client.shutdown()

        self.assertIsInstance(user, User)
        self.assertEqual(user.role, UserRole.ADMINISTRATOR)
        self.assertEqual(user.access_level, 100)

    async def test_authenticate_success(self) -> None:
        settings.MODE = "PROD"

        async def handler(_: httpx.Request) -> httpx.Response:
            return httpx.Response(
                status_code=200,
                json={
                    "id": "user-id",
                    "username": "admin@email.com",
                    "roles": ["ROLE_ADMINISTRATOR"],
                    "firstName": "John",
                    "lastName": "Doe",
                    "accessLevel": 50,
                },
            )

        transport = httpx.MockTransport(handler)

        auth_client = AuthClient()
        auth_client._client = httpx.AsyncClient(
            base_url="http://auth",
            transport=transport,
        )

        authenticator = UserAuthenticator(self.mapper, auth_client)

        user = await authenticator.authenticate("valid-token")

        await auth_client.shutdown()

        self.assertIsInstance(user, User)
        self.assertEqual(user.id, "user-id")
        self.assertEqual(user.email, "admin@email.com")
        self.assertEqual(user.role, UserRole.ADMINISTRATOR)
        self.assertEqual(user.name, "John Doe")
        self.assertEqual(user.access_level, 50)

    async def test_authenticate_invalid_token(self) -> None:
        settings.MODE = "PROD"

        async def handler(_: httpx.Request) -> httpx.Response:
            return httpx.Response(status_code=401)

        transport = httpx.MockTransport(handler)

        auth_client = AuthClient()
        auth_client._client = httpx.AsyncClient(
            base_url="http://auth",
            transport=transport,
        )

        authenticator = UserAuthenticator(self.mapper, auth_client)

        with self.assertRaises(NotAuthenticatedException):
            await authenticator.authenticate("invalid-token")

        await auth_client.shutdown()