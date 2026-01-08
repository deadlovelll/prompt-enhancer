import unittest
from types import SimpleNamespace
from uuid import uuid4

from application.document_uploads.use_cases import ListDocumentUploadsUseCase
from core.constants.user import UserRole
from domain.document_uploads.model import DocumentUpload
from domain.shared.exceptions import NotPermittedException
from infra.db.vector.client import VectorDbClient
from infra.db.common.repository.document_history import (
    DocumentHistoryRepository,
)
from infra.db.common.query import (
    CreateDocumentHistoryQuery,
    DeleteDocumentHistoryQuery,
    ListDocumentHistoryQuery,
    DocumentHistoryTupleCreator,
)
from infra.logger import Logger
from infra.utils.object_mapper import ObjectMapper


class TestListDocumentUploadsUseCaseIntegration(
    unittest.IsolatedAsyncioTestCase,
):

    async def asyncSetUp(self) -> None:
        self.client = VectorDbClient()
        await self.client.startup()
        self.object_mapper = ObjectMapper()
        self.logger = Logger()
        self.tuple_creator = DocumentHistoryTupleCreator()
        self.create_query = CreateDocumentHistoryQuery()
        self.list_query = ListDocumentHistoryQuery()
        self.delete_query = DeleteDocumentHistoryQuery()
        self.repo = DocumentHistoryRepository(
            client=self.client,
            object_mapper=self.object_mapper,
            list_query=self.list_query,
            create_query=self.create_query,
            delete_query=self.delete_query,
            tuple_creator=self.tuple_creator,
            logger=self.logger,
        )
        self.use_case = ListDocumentUploadsUseCase(repo=self.repo)

        self.admin = SimpleNamespace(
            id=str(uuid4()), 
            name="Admin", 
            role=UserRole.ADMINISTRATOR,
        )
        self.user = SimpleNamespace(
            id=str(uuid4()), 
            name="User", 
            role=UserRole.USER,
        )

        # Очистка истории перед каждым тестом
        async with self.client.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.execute("DELETE FROM document_history;")
                await conn.commit()

    async def asyncTearDown(self) -> None:
        async with self.client.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.execute("DELETE FROM document_history;")
                await conn.commit()
        await self.client.shutdown()

    async def test_happy_path_returns_documents(self) -> None:
        await self.repo.create(self.admin, 100, "Doc 1", 100)
        await self.repo.create(self.admin, 101, "Doc 2", 100)

        result = await self.use_case.execute(self.admin)

        self.assertEqual(len(result), 2)
        self.assertTrue(all(isinstance(r, DocumentUpload) for r in result))
        self.assertEqual({r.document_id for r in result}, {100, 101})

    async def test_user_cannot_execute(self) -> None:
        with self.assertRaises(Exception) as cm:
            await self.use_case.execute(self.user)
        self.assertTrue(hasattr(cm.exception, "__class__"))
        self.assertIsInstance(cm.exception, NotPermittedException)
