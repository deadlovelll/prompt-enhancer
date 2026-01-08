import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock

from application.document_uploads.use_cases import ListDocumentUploadsUseCase
from core.constants.user import UserRole
from domain.shared.exceptions import NotPermittedException
from domain.document_uploads.model import DocumentUpload
from infra.db.common.repository.document_history import (
    DocumentHistoryRepository,
)


class TestListDocumentUploadsUseCase(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self) -> None:
        self.mock_repo: AsyncMock = AsyncMock(spec=DocumentHistoryRepository)
        self.mock_repo.get_list = AsyncMock()
        
        self.use_case: ListDocumentUploadsUseCase = (
            ListDocumentUploadsUseCase(repo=self.mock_repo)
        )

        self.admin: SimpleNamespace = SimpleNamespace(
            id=1, 
            name="Admin", 
            role=UserRole.ADMINISTRATOR,
        )
        self.user: SimpleNamespace = SimpleNamespace(
            id=2, 
            name="User", 
            role=UserRole.USER,
        )

    async def test_execute_happy_path(self) -> None:
        fake_docs: list[DocumentUpload] = [
            DocumentUpload(
                id=1,
                document_id=100,
                access_level=100,
                document_name="Doc 1",
                created_at=None,
                created_by="1",
                created_by_name="Admin",
            )
        ]
        self.mock_repo.get_list.return_value = fake_docs

        result: list[DocumentUpload] = await self.use_case.execute(self.admin)

        self.mock_repo.get_list.assert_awaited_once_with(self.admin)
        self.assertEqual(result, fake_docs)

    async def test_execute_not_permitted(self) -> None:
        with self.assertRaises(NotPermittedException):
            await self.use_case.execute(self.user)