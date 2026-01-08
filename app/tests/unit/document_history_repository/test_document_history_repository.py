import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from psycopg.errors import FdwError

from domain.shared.exceptions import UnexpectedException, DatabaseException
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


class TestDocumentHistoryRepository(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self) -> None:
        self.client: AsyncMock = AsyncMock()
        self.object_mapper: ObjectMapper = ObjectMapper()
        self.create_query: CreateDocumentHistoryQuery = (
            CreateDocumentHistoryQuery()
        )
        self.delete_query: DeleteDocumentHistoryQuery = (
            DeleteDocumentHistoryQuery()
        )
        self.list_query: ListDocumentHistoryQuery = (
            ListDocumentHistoryQuery()
        )
        self.tuple_creator: DocumentHistoryTupleCreator = (
            DocumentHistoryTupleCreator()
        )
        self.logger: Logger = Logger()
        self.repo: DocumentHistoryRepository = DocumentHistoryRepository(
            client=self.client,
            object_mapper=self.object_mapper,
            list_query=self.list_query,
            create_query=self.create_query,
            delete_query=self.delete_query,
            tuple_creator=self.tuple_creator,
            logger=self.logger,
        )
        self.user: SimpleNamespace = SimpleNamespace(
            id=1, 
            name="Alice", 
            role="ADMINISTRATOR"
        )

    async def test_create_success(self):
        await self.repo.create(self.user, 123, "doc_name", 100)
        self.client.create_batch.assert_called_once()

    async def test_create_unexpected_exception(self):
        self.client.create_batch.side_effect = Exception("DB error")
        with self.assertRaises(UnexpectedException):
            await self.repo.create(self.user, 123, "doc_name", 100)
            
    async def test_create_database_exception(self):
        self.client.create_batch.side_effect = FdwError("DB error")
        with self.assertRaises(DatabaseException):
            await self.repo.create(self.user, 123, "doc_name", 100)

    async def test_list_returns_objects(self):
        row = (1, 123, "doc_name", 100, "2026-01-01", 1, "Alice")
        self.client.search.return_value = [row]

        with patch.object(
            self.object_mapper, 
            "map_from_raw", 
            return_value="mapped_obj"
        ):
            results = await self.repo.get_list(self.user)
            self.assertEqual(results, ["mapped_obj"])

    async def test_list_unexpected_exception(self):
        self.client.search.side_effect = Exception("DB error")
        with self.assertRaises(UnexpectedException):
            await self.repo.get_list(self.user)
            
    async def test_list_database_exception(self):
        self.client.search.side_effect = FdwError("DB error")
        with self.assertRaises(DatabaseException):
            await self.repo.get_list(self.user)

    async def test_delete_success(self):
        self.client.delete.return_value = True
        result = await self.repo.delete(self.user, 123)
        self.assertTrue(result)
        self.client.delete.assert_called_once()

    async def test_delete_unexpected_exception(self):
        self.client.delete.side_effect = Exception("DB error")
        with self.assertRaises(UnexpectedException):
            await self.repo.delete(self.user, 123)

    async def test_delete_database_exception(self):
        self.client.delete.side_effect = FdwError("DB error")
        with self.assertRaises(DatabaseException):
            await self.repo.delete(self.user, 123)