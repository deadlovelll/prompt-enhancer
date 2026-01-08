import unittest
import json
from unittest.mock import AsyncMock, MagicMock
from types import SimpleNamespace

from msgspec.structs import asdict
from fastapi_msgspec.responses import MsgSpecJSONResponse
from domain.shared.exceptions import (
    DatabaseException,
    NotAuthenticatedException,
    NotPermittedException,
    UnexpectedException,
)
from domain.document_uploads.model import DocumentUpload
from application.document_uploads.use_cases import ListDocumentUploadsUseCase
from infra.adapters.documents import ListDocumentsAdapter
from application.document_uploads.dto import DocumentUploadDTO


class TestListDocumentsAdapter(unittest.IsolatedAsyncioTestCase):
    
    async def asyncSetUp(self):
        self.use_case: AsyncMock = AsyncMock(spec=ListDocumentUploadsUseCase)
        self.authenticator: AsyncMock = AsyncMock()
        self.object_mapper: MagicMock = MagicMock()

        self.adapter: ListDocumentsAdapter = ListDocumentsAdapter(
            use_case=self.use_case,
            user_authenticator=self.authenticator,
            object_mapper=self.object_mapper,
        )

        self.user: SimpleNamespace = SimpleNamespace(
            id=1, 
            name="Alice", 
            role="ADMINISTRATOR",
        )

    async def test_happy_path(self):
        document: DocumentUpload = DocumentUpload(
            id=1,
            document_id=100,
            document_name="Test Doc",
            access_level=100,
            created_at=None,
            created_by="1",
            created_by_name="Alice",
        )
        self.authenticator.authenticate.return_value = self.user
        self.use_case.execute.return_value = [document]

        dto_mock: DocumentUploadDTO = DocumentUploadDTO(
            id=1,
            document_id=100,
            access_level=100,
            document_name="Test Doc",
            created_at=None,
            created_by="1",
            created_by_name="Alice",
        )
        self.object_mapper.map_to_presentation.return_value = dto_mock

        response: MsgSpecJSONResponse = (
            await self.adapter.get_uploaded_documents("token")
        )
        
        content: str = json.loads(response.body)
        self.assertEqual(content, [asdict(dto_mock)])

    async def test_not_permitted_exception(self):
        self.authenticator.authenticate.return_value = self.user
        self.use_case.execute.side_effect = NotPermittedException()

        response: MsgSpecJSONResponse = (
            await self.adapter.get_uploaded_documents("token")
        )
        content: str = json.loads(response.body)

        self.assertEqual(response.status_code, 403)
        self.assertEqual(
            content, 
            "У Вас нет прав на выполнение этого действия",
        )

    async def test_not_authenticated_exception(self):
        self.authenticator.authenticate.side_effect = (
            NotAuthenticatedException()
        )

        response: MsgSpecJSONResponse = (
            await self.adapter.get_uploaded_documents("token")
        )
        content: str = json.loads(response.body)

        self.assertEqual(response.status_code, 403)
        self.assertEqual(content, "Пользователь не аутентифицирован")

    async def test_database_exception(self):
        self.authenticator.authenticate.return_value = self.user
        self.use_case.execute.side_effect = DatabaseException()

        response: MsgSpecJSONResponse = (
            await self.adapter.get_uploaded_documents("token")
        )
        content: str = json.loads(response.body)

        self.assertEqual(response.status_code, 500)
        self.assertEqual(content, "Ошибка запроса, попробуйте позже")

    async def test_unexpected_exception(self):
        self.authenticator.authenticate.return_value = self.user
        self.use_case.execute.side_effect = UnexpectedException()

        response: MsgSpecJSONResponse = (
            await self.adapter.get_uploaded_documents("token")
        )
        content: str = json.loads(response.body)

        self.assertEqual(response.status_code, 500)
        self.assertEqual(
            content, 
            "Что то произошло не так при исполнении запроса",
        )
