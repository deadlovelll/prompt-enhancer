import unittest
from random import randint
from uuid import uuid4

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

        await self.repo.create(doc_id, chunks, vectors)

        results: list[DocumentChunk] = await self.repo.get([vectors[0]])
        self.assertTrue(any(r.document_id == doc_id for r in results))

        await self.repo.delete(doc_id)

    async def test_get_document(self):
        doc_id: int  = randint(1000, 9999)
        chunks: list[tuple[str, str]] = [(str(uuid4()), "Поисковый фрагмент")]
        vectors: list[list[float]] = [[0.7] * self.vector_dim]

        await self.repo.create(doc_id, chunks, vectors)

        results: list[DocumentChunk] = await self.repo.get([vectors[0]])
        self.assertTrue(len(results) > 0)
        self.assertEqual(results[0].document_id, doc_id)
        self.assertIn("Поисковый фрагмент", results[0].text)

        await self.repo.delete(doc_id)

    async def test_delete_document(self):
        doc_id: int = randint(1000, 9999)
        chunks: list[tuple[str, str]] = [(str(uuid4()), "Удаляемый фрагмент")]
        vectors: list[list[float]] = [[0.2] * self.vector_dim]

        await self.repo.create(doc_id, chunks, vectors)

        await self.repo.delete(doc_id)

        results: list[DocumentChunk] = await self.repo.get([vectors[0]])
        self.assertFalse(any(r.document_id == doc_id for r in results))
