import random
import unittest
from unittest.mock import AsyncMock, MagicMock
from types import SimpleNamespace

from core.constants.user import UserRole
from domain.document_chunks.model.model import DocumentChunk
from domain.shared.exceptions import DatabaseException, UnexpectedException
from infra.db.vector.client.client import VectorDbClient
from infra.db.vector.exceptions import VECTOR_DATABASE_EXCEPTIONS
from infra.db.vector.query import (
    CreateDocumentChunkQuery,
    DeleteQuery,
    ListDocumentsQuery,
    TupleCreator,
)
from infra.db.vector.repository.document.repository import (
    VectorDocumentRepository,
)
from infra.logger import Logger
from infra.utils.object_mapper import ObjectMapper


class TestVectorDocumentRepository(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.mock_client: AsyncMock = AsyncMock(spec=VectorDbClient)
        self.mock_mapper: MagicMock = MagicMock(spec=ObjectMapper)
        self.mock_list_query: MagicMock = MagicMock(spec=ListDocumentsQuery)
        self.mock_create_query: MagicMock = MagicMock(
            spec=CreateDocumentChunkQuery,
        )
        self.mock_tuple_creator: MagicMock = MagicMock(spec=TupleCreator)
        self.mock_logger: MagicMock = MagicMock(spec=Logger)
        self.delete_query: MagicMock = MagicMock(spec=DeleteQuery)

        self.repo: VectorDocumentRepository = VectorDocumentRepository(
            client=self.mock_client,
            object_mapper=self.mock_mapper,
            list_query=self.mock_list_query,
            create_query=self.mock_create_query,
            tuple_creator=self.mock_tuple_creator,
            delete_query=self.delete_query,
            logger=self.mock_logger,
        )
        self.user: SimpleNamespace = SimpleNamespace(
            id=1, 
            role=UserRole.USER,
            access_level=100,
        )

    async def test_create_success(self):
        self.mock_tuple_creator.create.return_value = [
            ("1", "text", "vector_str", 2),
        ]
        self.mock_create_query.get.return_value = "INSERT INTO test_query"
        await self.repo.create(
            user=self.user,
            document_id=2,
            semantic_chunks=[("1", "text")],
            vectors=[[0.1, 0.2]],
            access_level=100,
        )

        self.mock_tuple_creator.create.assert_called_once()
        self.mock_create_query.get.assert_called_once()
        self.mock_client.create_batch.assert_awaited_once_with(
            "INSERT INTO test_query",
            [("1", "text", "vector_str", 2)],
        )

    async def test_create_database_unexpected_exception(self):
        self.mock_tuple_creator.create.return_value = [
            ("1", "text", "vector_str", 2),
        ]
        self.mock_create_query.get.return_value = "INSERT INTO test_query"
        self.mock_client.create_batch.side_effect = Exception("os error")
        with self.assertRaises(UnexpectedException):
            await self.repo.create(
                user=self.user,
                document_id=2,
                semantic_chunks=[("1", "text")],
                vectors=[[0.1, 0.2]],
                access_level=100,
            )

    async def test_create_database_db_exception(self):
        random_vector_database_exception_idx: int = random.randint(
            0,
            len(VECTOR_DATABASE_EXCEPTIONS)-1,
        )
        exception: Exception = VECTOR_DATABASE_EXCEPTIONS[
            random_vector_database_exception_idx
        ]
        self.mock_tuple_creator.create.return_value = [
            ("1", "text", "vector_str", 2),
        ]
        self.mock_create_query.get.return_value = "INSERT INTO test_query"
        self.mock_client.create_batch.side_effect = exception
        with self.assertRaises(DatabaseException):
            await self.repo.create(
                user=self.user,
                document_id=2,
                semantic_chunks=[("1", "text")],
                vectors=[[0.1, 0.2]],
                access_level=100,
            )

    async def test_get_success(self):
        rows: list[tuple[int, int, str, float]] = [
            (1, 2, "chunk text", 0.123),
        ]
        self.mock_list_query.get.return_value = "SELECT ... FROM test"
        self.mock_client.search.return_value = rows

        mapped_chunk: MagicMock = MagicMock(spec=DocumentChunk)
        self.mock_mapper.map_from_raw.return_value = mapped_chunk
        result: list[DocumentChunk] = await self.repo.get(
            self.user,
            vectors=[[0.1, 0.2]],
        )

        self.mock_list_query.get.assert_called_once()
        self.mock_client.search.assert_awaited_once()
        self.mock_mapper.map_from_raw.assert_called_once()
        self.assertEqual(result, [mapped_chunk])

    async def test_get_database_unexcpected_exception(self):
        self.mock_list_query.get.return_value = "SELECT ... FROM test"
        self.mock_client.search.side_effect = Exception("DB error")
        
        with self.assertRaises(UnexpectedException):
            await self.repo.get(user=self.user, vectors=[[0.1, 0.2]])

    async def test_get_database_db_exception(self):
        random_vector_database_exception_idx: int = random.randint(
            0,
            len(VECTOR_DATABASE_EXCEPTIONS)-1,
        )
        exception: Exception = VECTOR_DATABASE_EXCEPTIONS[
            random_vector_database_exception_idx
        ]
        self.mock_list_query.get.return_value = "SELECT ... FROM test"
        self.mock_client.search.side_effect = exception

        with self.assertRaises(DatabaseException):
            await self.repo.get(user=self.user, vectors=[[0.1, 0.2]])

    async def test_delete_success(self):
        self.delete_query.get.return_value = "DELETE ... FROM test"
        
        await self.repo.delete(user=self.user, document_id=2)

        self.delete_query.get.assert_called_once()
        self.mock_client.delete.assert_awaited_once_with(
            "DELETE ... FROM test",
            [2],
        )

    async def test_delete_database_unexcpected_exception(self):
        self.delete_query.get.return_value = "DELETE ... FROM test"
        self.mock_client.delete.side_effect = Exception("DB error")
        
        with self.assertRaises(UnexpectedException):
            await self.repo.delete(self.user, 2)

    async def test_delete_database_exception(self):
        random_vector_database_exception_idx: int = random.randint(
            0,
            len(VECTOR_DATABASE_EXCEPTIONS)-1,
        )
        exception: Exception = VECTOR_DATABASE_EXCEPTIONS[
            random_vector_database_exception_idx
        ]
        self.delete_query.get.return_value = "DELETE ... FROM test"
        self.mock_client.delete.side_effect = exception

        with self.assertRaises(DatabaseException):
            await self.repo.delete(self.user, 2)
