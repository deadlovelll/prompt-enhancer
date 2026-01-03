import json
import unittest
from unittest.mock import AsyncMock

from fastapi_msgspec.responses import MsgSpecJSONResponse

from application.documents.use_cases import DeleteDocumentUseCase
from core.constants.user import UserRole
from domain.shared.exceptions import (
    DatabaseException,
    UnexpectedException,
    NotPermittedException,
    NotAuthenticatedException,
    NoSuchDocumentException,
)
from domain.user.model import User
from infra.adapters.documents import DeleteDocumentAdapter
from infra.auth import UserAuthenticator


class TestDeleteDocumentAdapter(unittest.IsolatedAsyncioTestCase):

    def setUp(self):
        self.user: User = User(
            id=1, 
            name="John Doe", 
            email="john@example.com",
            access_level=100, 
            role=UserRole.ADMINISTRATOR,
        )
        self.auth_mock: AsyncMock = AsyncMock(spec=UserAuthenticator)
        self.auth_mock.authenticate.return_value = self.user

    async def _get_response_content(
        self, 
        response: MsgSpecJSONResponse,
    ) -> str:
        
        return json.loads(response.body.decode("utf-8"))

    async def test_delete_document_success(self):
        use_case_mock: AsyncMock = AsyncMock(spec=DeleteDocumentUseCase)
        adapter = DeleteDocumentAdapter(
            use_case=use_case_mock,
            user_authenticator=self.auth_mock,
        )

        document_id: int = 123
        response: MsgSpecJSONResponse = await adapter.delete_document(
            access_token="token",
            document_id=document_id,
        )

        self.auth_mock.authenticate.assert_awaited_once_with("token")
        use_case_mock.execute.assert_awaited_once_with(self.user, document_id)
        self.assertEqual(response.status_code, 200)
        content: str = await self._get_response_content(response)
        self.assertEqual(content, "Документ успешно удален")

    async def test_delete_document_database_exception(self):
        use_case_mock: AsyncMock = AsyncMock(spec=DeleteDocumentUseCase)
        use_case_mock.execute.side_effect = DatabaseException()
        adapter: DeleteDocumentAdapter = DeleteDocumentAdapter(
            use_case=use_case_mock,
            user_authenticator=self.auth_mock,
        )

        document_id: int = 123
        response: MsgSpecJSONResponse = await adapter.delete_document(
            "token", 
            document_id,
        )

        self.assertEqual(response.status_code, 500)
        content: str = await self._get_response_content(response)
        self.assertEqual(content, "Ошибка запроса, попробуйте позже")

    async def test_delete_document_unexpected_exception(self):
        use_case_mock: AsyncMock = AsyncMock(spec=DeleteDocumentUseCase)
        use_case_mock.execute.side_effect = UnexpectedException()
        adapter: DeleteDocumentAdapter = DeleteDocumentAdapter(
            use_case=use_case_mock,
            user_authenticator=self.auth_mock,
        )

        document_id: int = 123
        response: MsgSpecJSONResponse = await adapter.delete_document(
            "token", 
            document_id,
        )

        self.assertEqual(response.status_code, 500)
        content: MsgSpecJSONResponse = await self._get_response_content(
            response,
        )
        self.assertEqual(
            content,
            "Что то произошло не так при исполнении запроса",
        )

    async def test_delete_document_not_permitted_exception(self):
        use_case_mock: AsyncMock = AsyncMock(spec=DeleteDocumentUseCase)
        use_case_mock.execute.side_effect = NotPermittedException()
        adapter: DeleteDocumentAdapter = DeleteDocumentAdapter(
            use_case=use_case_mock,
            user_authenticator=self.auth_mock,
        )

        document_id: int = 123
        response: MsgSpecJSONResponse = await adapter.delete_document(
            "token", 
            document_id,
        )

        self.assertEqual(response.status_code, 403)
        content: str = await self._get_response_content(response)
        self.assertEqual(content, "У Вас нет прав на выполнение этого действия")

    async def test_delete_document_not_authenticated_exception(self):
        use_case_mock: AsyncMock = AsyncMock(spec=DeleteDocumentUseCase)
        adapter: DeleteDocumentAdapter = DeleteDocumentAdapter(
            use_case=use_case_mock,
            user_authenticator=self.auth_mock,
        )
        self.auth_mock.authenticate.side_effect = NotAuthenticatedException()

        document_id: int = 123
        response: MsgSpecJSONResponse = await adapter.delete_document(
            "token", 
            document_id,
        )

        self.assertEqual(response.status_code, 403)
        content: str = await self._get_response_content(response)
        self.assertEqual(content, "Пользователь не аутентифицирован")

    async def test_delete_document_no_such_document_exception(self):
        use_case_mock: AsyncMock = AsyncMock(spec=DeleteDocumentUseCase)
        use_case_mock.execute.side_effect = NoSuchDocumentException()
        adapter: DeleteDocumentAdapter = DeleteDocumentAdapter(
            use_case=use_case_mock,
            user_authenticator=self.auth_mock,
        )

        document_id: int = 123
        response: MsgSpecJSONResponse = await adapter.delete_document(
            "token", 
            document_id,
        )

        self.assertEqual(response.status_code, 403)
        content: str = await self._get_response_content(response)
        self.assertEqual(
            content,
            "Документ не существует, или у вас нет прав "
            "на выполнение этого действия",
        )
