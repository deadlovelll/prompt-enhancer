import unittest
from unittest.mock import patch, AsyncMock
from types import SimpleNamespace
from uuid import uuid4

from psycopg.errors import TrimError

from core.constants.user import UserRole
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
from infra.db.vector.client import VectorDbClient
from domain.document_uploads.model import DocumentUpload
from domain.shared.exceptions import DatabaseException, UnexpectedException


class TestDocumentHistoryRepositoryIntegration(
    unittest.IsolatedAsyncioTestCase,
):
    async def asyncSetUp(self) -> None:
        self.client: VectorDbClient = VectorDbClient()
        await self.client.startup()
        self.object_mapper: ObjectMapper = ObjectMapper()
        self.logger: Logger = Logger()
        self.tuple_creator: DocumentHistoryTupleCreator = (
            DocumentHistoryTupleCreator()
        )
        self.create_query: CreateDocumentHistoryQuery = (
            CreateDocumentHistoryQuery()
        )
        self.list_query: ListDocumentHistoryQuery = ListDocumentHistoryQuery()
        self.delete_query: DeleteDocumentHistoryQuery = (
            DeleteDocumentHistoryQuery()
        )
        self.repo: DocumentHistoryRepository = DocumentHistoryRepository(
            client=self.client,
            object_mapper=self.object_mapper,
            list_query=self.list_query,
            create_query=self.create_query,
            delete_query=self.delete_query,
            tuple_creator=self.tuple_creator,
            logger=self.logger,
        )
        
        self.admin: SimpleNamespace = SimpleNamespace(
            id=str(uuid4()), 
            name="Admin", 
            role=UserRole.ADMINISTRATOR,
        )
        self.user: SimpleNamespace = SimpleNamespace(
            id=str(uuid4()), 
            name="User", 
            role=UserRole.USER,
        )
        self.user1: SimpleNamespace = SimpleNamespace(
            id=str(uuid4()),
            name="User1",
            role=UserRole.USER,
        )
        self.user2: SimpleNamespace = SimpleNamespace(
            id=str(uuid4()),
            name="User2",
            role=UserRole.USER,
        )
        return await super().asyncSetUp()
    
    async def asyncTearDown(self):
        async with self.client.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    "DELETE FROM document_history;",
                )
                await conn.commit()
        await self.client.shutdown()
    
    async def test_create_document(self) -> None:
        document_id: int = 100
        document_name: str = "Integration Test Doc"
        await self.repo.create(self.admin, document_id, document_name, 100)

        results: list[DocumentUpload] = await self.repo.get_list(self.admin)
        self.assertTrue(any(r.document_id == document_id for r in results))
        
    async def test_list_document(self) -> None:
        document_id: int = 101
        document_name: str = "List Test Doc"
        await self.repo.create(self.admin, document_id, document_name, 100)

        results: list[DocumentUpload] = await self.repo.get_list(self.admin)
        self.assertEqual(len(results), 1)
        doc: DocumentUpload = results[0]
        self.assertIsInstance(doc, DocumentUpload)
        self.assertEqual(doc.document_id, document_id)
        self.assertEqual(doc.created_by, self.admin.id)
        
    async def test_delete_document(self) -> None:
        document_id: int = 102
        document_name: str = "Delete Test Doc"
        await self.repo.create(self.admin, document_id, document_name, 100)

        deleted: bool = await self.repo.delete(self.admin, document_id)
        self.assertTrue(deleted)

        results: list[DocumentUpload] = await self.repo.get_list(self.admin)
        self.assertFalse(any(r.document_id == document_id for r in results))
        
    async def test_user_cannot_see_other_users_documents(self) -> None:
        await self.repo.create(self.admin, 103, "Admin Doc", 100)
        results: list[DocumentUpload] = await self.repo.get_list(self.user)
        self.assertFalse(any(r.document_id == 103 for r in results))
        
    async def test_delete_nonexistent_document_returns_false(self) -> None:
        deleted: bool = await self.repo.delete(self.admin, 9999)
        self.assertFalse(deleted)

    async def test_user_cannot_delete_others_document(self) -> None:
        document_id: int = 104
        document_name: str = "Protected Doc"
        await self.repo.create(self.user1, document_id, document_name, 100)

        deleted: bool = await self.repo.delete(self.user2, document_id)
        self.assertFalse(deleted)

        results: list[DocumentUpload] = await self.repo.get_list(self.user1)
        self.assertTrue(any(r.document_id == document_id for r in results))

        deleted_by_admin: bool = await self.repo.delete(self.admin, document_id)
        self.assertTrue(deleted_by_admin)
        
    async def test_create_raises_unexpected_exception(self) -> None:
        document_id: int = 200
        document_name: str = "Error Doc"

        with patch(
            "infra.db.vector.client.client.VectorDbClient.create_batch", 
            AsyncMock(side_effect=Exception("DB error"))
        ):
            with self.assertRaises(UnexpectedException):
                await self.repo.create(
                    self.admin, 
                    document_id, 
                    document_name,
                    100,
                )
                
    async def test_create_raises_database_exception(self) -> None:
        document_id: int = 200
        document_name: str = "Error Doc"

        with patch(
            "infra.db.vector.client.client.VectorDbClient.create_batch", 
            AsyncMock(side_effect=TrimError("DB error"))
        ):
            with self.assertRaises(DatabaseException):
                await self.repo.create(
                    self.admin, 
                    document_id, 
                    document_name,
                    100,
                )
                
    async def test_list_raises_unexpected_exception(self) -> None:
        with patch(
            "infra.db.vector.client.client.VectorDbClient.search", 
            AsyncMock(side_effect=TimeoutError("DB error"))
        ):
            with self.assertRaises(UnexpectedException):
                await self.repo.get_list(self.admin)

    async def test_list_raises_database_exception(self) -> None:
        with patch(
            "infra.db.vector.client.client.VectorDbClient.search", 
            AsyncMock(side_effect=TrimError("DB error"))
        ):
            with self.assertRaises(DatabaseException):
                await self.repo.get_list(self.admin)

    async def test_delete_raises_database_exception(self) -> None:
        document_id: int = 201
        with patch(
            "infra.db.vector.client.client.VectorDbClient.delete", 
            AsyncMock(side_effect=TrimError("DB error"))
        ):
            with self.assertRaises(DatabaseException):
                await self.repo.delete(self.admin, document_id)
                   
    async def test_delete_raises_unexpected_exception(self) -> None:
        document_id: int = 201
        with patch(
            "infra.db.vector.client.client.VectorDbClient.delete", 
            AsyncMock(side_effect=Exception("DB error"))
        ):
            with self.assertRaises(UnexpectedException):
                await self.repo.delete(self.admin, document_id)