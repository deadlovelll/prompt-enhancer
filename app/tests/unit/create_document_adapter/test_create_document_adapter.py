import unittest
from unittest.mock import AsyncMock, MagicMock
from types import SimpleNamespace

from fastapi import UploadFile
from fastapi_msgspec.responses import MsgSpecJSONResponse
import msgspec

from core.constants.user import UserRole
from domain.documents.model import Document
from domain.shared.exceptions import (
    DatabaseException,
    EmptyDocumentException,
    UnexpectedException,
    NotPermittedException
)
from infra.utils import ObjectMapper
from infra.auth import UserAuthenticator
from infra.clients.auth import AuthClient
from infra.adapters.documents.create import CreateDocumentAdapter


class TestCreateDocumentAdapterUnit(unittest.IsolatedAsyncioTestCase):

    def setUp(self) -> None:
        self.use_case: MagicMock = MagicMock()
        self.use_case.execute = AsyncMock()
        self.user: SimpleNamespace = SimpleNamespace(
            id=1, 
            role=UserRole.ADMINISTRATOR,
            access_level=100,
        )

        self.object_mapper: AsyncMock = AsyncMock(spec=ObjectMapper)
        self.file_mapper: MagicMock = MagicMock()
        self.file_mapper.map = AsyncMock()
        self.mock_user_data: dict[str, str | int] = {
            "id": 1,
            "name": "John Doe",
            "email": "admin@email.com",
            "access_level": 100,
            "role": "administrator",
        }
        self.auth_client: AsyncMock = AsyncMock(spec=AuthClient)
        self.auth_client.get.return_value = self.mock_user_data
        self.user_auth: UserAuthenticator = UserAuthenticator(
            object_mapper=self.object_mapper,
            auth_client=self.auth_client,
        )

        self.adapter: CreateDocumentAdapter = CreateDocumentAdapter(
            use_case=self.use_case,
            file_mapper=self.file_mapper,
            user_authenticator=self.user_auth,
        )

        self.file = MagicMock(spec=UploadFile)
        self.document = MagicMock(spec=Document)

        self.file_mapper.map.return_value = self.document
        self.access_token: str = "fake-access-token"

    async def test_success(self) -> None:
        self.adapter._user_authenticator = AsyncMock()
        self.adapter._user_authenticator.authenticate.return_value = self.user

        response: MsgSpecJSONResponse = await self.adapter.create_document(
            access_token=self.access_token,
            file=self.file,
            file_id=1,
            access_level=100,
        )

        self.file_mapper.map.assert_awaited_once_with(self.file, 1)
        self.use_case.execute.assert_awaited_once_with(
            self.user,
            self.document,
            100,
        )

        self.assertIsInstance(response, MsgSpecJSONResponse)
        self.assertEqual(response.status_code, 200)
        content: str = msgspec.json.decode(response.body)
        self.assertEqual(content, "Документ успешно загружен")
        
    async def test_unauthenticated_exception_user_not_found(self) -> None:
        self.auth_client.get.return_value = None
        response: MsgSpecJSONResponse = await self.adapter.create_document(
            access_token=self.access_token,
            file=self.file, 
            file_id=1,
            access_level=100,
        )
        self.assertEqual(response.status_code, 403)
        content: str = msgspec.json.decode(response.body)
        self.assertEqual(content, "Пользователь не аутентифицирован")
        
    async def test_unauthenticated_exception_with_empty_token(self) -> None:
        self.access_token = None
        response: MsgSpecJSONResponse = await self.adapter.create_document(
            access_token=self.access_token,
            file=self.file, 
            file_id=1,
            access_level=100,
        )
        self.assertEqual(response.status_code, 403)
        content: str = msgspec.json.decode(response.body)
        self.assertEqual(content, "Пользователь не аутентифицирован")
        
    async def test_not_permitted_exception(self) -> None:
        self.use_case.execute.side_effect = NotPermittedException()

        response: MsgSpecJSONResponse = await self.adapter.create_document(
            access_token=self.access_token,
            file=self.file, 
            file_id=1,
            access_level=100,
        )

        self.assertEqual(response.status_code, 403)
        content: str = msgspec.json.decode(response.body)
        self.assertEqual(
            content, 
            "У Вас нет прав на выполнение этого действия",
        )

    async def test_database_exception(self) -> None:
        self.use_case.execute.side_effect = DatabaseException()

        response: MsgSpecJSONResponse = await self.adapter.create_document(
            access_token=self.access_token,
            file=self.file, 
            file_id=1,
            access_level=100,
        )

        self.assertEqual(response.status_code, 500)
        content: str = msgspec.json.decode(response.body)
        self.assertEqual(content, "Ошибка запроса, попробуйте позже")

    async def test_empty_document_exception(self) -> None:
        self.file_mapper.map.side_effect = EmptyDocumentException()

        response: MsgSpecJSONResponse = await self.adapter.create_document(
            access_token=self.access_token,
            file=self.file, 
            file_id=1,
            access_level=100,
        )

        self.assertEqual(response.status_code, 400)
        content: str = msgspec.json.decode(response.body)
        self.assertEqual(content, "Пустой документ")

    async def test_unexpected_exception(self) -> None:
        self.use_case.execute.side_effect = UnexpectedException()

        response: MsgSpecJSONResponse = await self.adapter.create_document(
            access_token=self.access_token,
            file=self.file, 
            file_id=1,
            access_level=100,
        )

        self.assertEqual(response.status_code, 500)
        content: str = msgspec.json.decode(response.body)
        self.assertEqual(
            content,
            "Что то произошло не так при исполнении запроса",
        )
