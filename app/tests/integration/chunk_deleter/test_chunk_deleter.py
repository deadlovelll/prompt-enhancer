import unittest
from uuid import uuid4
from random import randint

from application.documents.services import ChunkDeleter
from domain.document_chunks.model import DocumentChunk
from infra.db.text.repository.document import TextDocumentRepository
from infra.db.text.query import ActionCreator, SearchQueryBuilder
from infra.db.vector.repository.document import VectorDocumentRepository
from infra.db.text.client.client import TextDbClient
from infra.db.vector.client import VectorDbClient
from infra.utils.object_mapper import ObjectMapper
from infra.logger import Logger
from infra.db.vector.query import (
    CreateDocumentChunkQuery,
    ListDocumentsQuery,
    DeleteQuery,
    TupleCreator,
)


class TestChunkDeleterIntegration(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.vector_client: VectorDbClient = VectorDbClient()
        await self.vector_client.startup()
        self.text_client: TextDbClient = TextDbClient()
        await self.text_client.startup()

        self.vector_repo: VectorDocumentRepository = VectorDocumentRepository(
            client=self.vector_client,
            object_mapper=ObjectMapper(),
            list_query=ListDocumentsQuery(),
            create_query=CreateDocumentChunkQuery(),
            delete_query=DeleteQuery(),
            tuple_creator=TupleCreator(),
            logger=Logger(),
        )

        self.text_repo: TextDocumentRepository = TextDocumentRepository(
            client=self.text_client,
            search_query_builder=SearchQueryBuilder(), 
            action_creator=ActionCreator(),       
            logger=Logger(),
        )

        self.deleter: ChunkDeleter = ChunkDeleter(
            text_repo=self.text_repo,
            vector_repo=self.vector_repo,
        )
        self.test_index: str = "document_test"
        if not await self.text_client._client.indices.exists(
            index=self.test_index,
        ):
            await self.text_client._client.indices.create(
                index=self.test_index,
            )

    async def asyncTearDown(self):
        await self.vector_client.shutdown()
        await self.text_client._client.indices.delete(index=self.test_index)
        await self.text_client._client.close()

    async def test_delete_removes_chunks_from_both_repos(self):
        doc_id: int = randint(1000, 9999)

        chunks: list[tuple[str, str]] = [(str(uuid4()), "Тестовый фрагмент")]
        vectors: list[list[float]] = [[0.1] * 384]  
        await self.vector_repo.create(doc_id, chunks, vectors)

        await self.text_client._client.index(
            index=self.test_index,
            id=str(doc_id),
            document={"document_id": doc_id, "text": "Тестовый фрагмент"},
        )
        await self.text_client._client.indices.refresh(index=self.test_index)

        vector_results: list[DocumentChunk] = await self.vector_repo.get(
            [vectors[0]],
        )
        self.assertTrue(any(r.document_id == doc_id for r in vector_results))

        text_results: list[DocumentChunk] = await self.text_repo.get(
            "Тестовый", 
            self.test_index,
        )
        self.assertTrue(any(r.document_id == doc_id for r in text_results))

        await self.deleter.delete(doc_id)

        vector_results_after: list[DocumentChunk] = await self.vector_repo.get(
            [vectors[0]],
        )
        self.assertFalse(
            any(r.document_id == doc_id for r in vector_results_after)
        )

        text_results_after: list[DocumentChunk] = await self.text_repo.get(
            "Тестовый", 
            self.test_index,
        )
        self.assertFalse(
            any(r.document_id == doc_id for r in text_results_after)
        )