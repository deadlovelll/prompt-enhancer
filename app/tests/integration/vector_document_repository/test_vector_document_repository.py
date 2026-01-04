from random import randint
import unittest
from unittest.mock import patch, AsyncMock
from uuid import uuid4

from psycopg.errors import DataError

from core.constants.user import UserRole
from domain.user.model import User
from domain.shared.exceptions import (
    DatabaseException,
    UnexpectedException
)
from domain.document_chunks.model.model import DocumentChunk
from infra.db.vector.client import VectorDbClient
from infra.db.vector.query import (
    CreateDocumentChunkQuery,
    DeleteQuery,
    ListDocumentsQuery,
    TupleCreator,
)
from infra.db.vector.repository.document import VectorDocumentRepository
from infra.logger import Logger
from infra.utils.object_mapper import ObjectMapper


class TestVectorDocumentRepositoryIntegration(
    unittest.IsolatedAsyncioTestCase,
):

    async def asyncSetUp(self):
        self.client: VectorDbClient = VectorDbClient()
        await self.client.startup()
        self.object_mapper: ObjectMapper = ObjectMapper()
        self.logger: Logger = Logger()
        self.tuple_creator: TupleCreator = TupleCreator()
        self.create_query: CreateDocumentChunkQuery = (
            CreateDocumentChunkQuery()
        )
        self.list_query: ListDocumentsQuery = ListDocumentsQuery()
        self.delete_query: DeleteQuery = DeleteQuery()
        self.vector_dim: int = 384
        
        self.user = User(
            id=1,
            name="John Doe",
            email="admin@email.com",
            access_level=100,
            role=UserRole.ADMINISTRATOR,
        )

        self.repo: VectorDocumentRepository = VectorDocumentRepository(
            client=self.client,
            object_mapper=self.object_mapper,
            list_query=self.list_query,
            create_query=self.create_query,
            delete_query=self.delete_query,
            tuple_creator=self.tuple_creator,
            logger=self.logger,
        )

    async def asyncTearDown(self):
        await self.client.shutdown()

    async def test_create_document(self):
        doc_id: int = randint(1000, 9999)
        chunks: list[tuple[str, str]] = [
            (str(uuid4()), "Тестовый фрагмент 1"),
            (str(uuid4()), "Фрагмент 2"),
        ]
        vectors: list[list[float]] = [
            [0.1] * self.vector_dim,
            [0.4] * self.vector_dim,
        ]

        await self.repo.create(self.user, doc_id, chunks, vectors, 100)

        results: list[DocumentChunk] = await self.repo.get(
            self.user, 
            [vectors[0]],
        )
        self.assertTrue(any(r.document_id == doc_id for r in results))

        await self.repo.delete(self.user, doc_id)

    async def test_get_document(self):
        doc_id: int  = randint(1000, 9999)
        chunks: list[tuple[str, str]] = [(str(uuid4()), "Поисковый фрагмент")]
        vectors: list[list[float]] = [[0.7] * self.vector_dim]

        await self.repo.create(self.user, doc_id, chunks, vectors, 100)

        results: list[DocumentChunk] = await self.repo.get(
            self.user, 
            [vectors[0]],
        )
        self.assertTrue(len(results) > 0)
        self.assertEqual(results[0].document_id, doc_id)
        self.assertIn("Поисковый фрагмент", results[0].text)

        await self.repo.delete(self.user, doc_id)

    async def test_delete_document(self):
        doc_id: int = randint(1000, 9999)
        chunks: list[tuple[str, str]] = [(str(uuid4()), "Удаляемый фрагмент")]
        vectors: list[list[float]] = [[0.2] * self.vector_dim]

        await self.repo.create(self.user, doc_id, chunks, vectors, 100)

        await self.repo.delete(self.user, doc_id)

        results: list[DocumentChunk] = await self.repo.get(
            self.user, 
            [vectors[0]],
        )
        self.assertFalse(any(r.document_id == doc_id for r in results))

    async def test_delete_other_users_document_does_nothing(self):
        doc_id: int = randint(1000, 9999)
        chunks: list[tuple[str, str]] = [(str(uuid4()), "Чужой фрагмент")]
        vectors: list[list[float]] = [[0.3] * self.vector_dim]

        other_user_id: str = str(uuid4())
        await self.repo.create(
            User(
                id=other_user_id,
                name="Other",
                email="other@email.com",
                access_level=100,
                role=UserRole.USER,
            ),
            doc_id,
            chunks,
            vectors,
            100,
        )

        normal_user_id = str(uuid4())
        normal_user = User(
            id=normal_user_id,
            name="Normal",
            email="normal@email.com",
            access_level=100,
            role=UserRole.USER,
        )
        await self.repo.delete(normal_user, doc_id)

        results: list[DocumentChunk] = await self.repo.get(
            normal_user, 
            [vectors[0]],
        )
        self.assertTrue(any(r.document_id == doc_id for r in results))

        await self.repo.delete(
            User(
                id=other_user_id,
                name="Other",
                email="other@email.com",
                access_level=100,
                role=UserRole.USER,
            ),
            doc_id,
        )

    async def test_create_raises_database_exception_patch(self):
        chunks: list[tuple[str, str]] = [("1", "Text")]
        with patch(
            "infra.db.vector.client.VectorDbClient.create_batch",
            new=AsyncMock(side_effect=Exception("DB fail")),
        ), self.assertRaises(UnexpectedException):
            await self.repo.create(
                self.user, 
                10, 
                chunks, 
                [[0.1]*self.vector_dim], 
                100,
            )
            
    async def test_create_raises_unexpected_exception_patch(self):
        chunks: list[tuple[str, str]]  = [("1", "Text")]
        with patch(
            "infra.db.vector.client.VectorDbClient.create_batch",
            new=AsyncMock(side_effect=DataError("DB fail")),
        ), self.assertRaises(DatabaseException):
            await self.repo.create(
                self.user, 
                10, 
                chunks, 
                [[0.1]*self.vector_dim], 
                100,
            )

    async def test_get_raises_database_exception_patch(self):
        with patch(
            "infra.db.vector.client.VectorDbClient.search",
            new=AsyncMock(side_effect=DataError("DB fail")),
        ), self.assertRaises(DatabaseException):
            await self.repo.get(self.user, [[0.1]*self.vector_dim])
            
    async def test_get_raises_unexpected_exception_patch(self):
        with patch(
            "infra.db.vector.client.VectorDbClient.search",
            new=AsyncMock(side_effect=ValueError("fail")),
        ), self.assertRaises(UnexpectedException):
            await self.repo.get(self.user, [[0.1]*self.vector_dim])

    async def test_delete_raises_database_exception_patch(self):
        with patch(
            "infra.db.vector.client.VectorDbClient.delete",
            new=AsyncMock(side_effect=DataError("DB fail")),
        ), self.assertRaises(DatabaseException):
            await self.repo.delete(self.user, 123)