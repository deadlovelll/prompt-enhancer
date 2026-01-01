import unittest

from elastic_transport import ObjectApiResponse

from domain.document_chunks.model.model import DocumentChunk
from infra.db.text.client.client import TextDbClient
from infra.db.text.query import (
    ActionCreator,
    SearchQueryBuilder,
)
from infra.db.text.repository.document.repository import TextDocumentRepository
from infra.logger import Logger


class TestTextDocumentRepositoryIntegration(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.client: TextDbClient = TextDbClient()
        await self.client.startup()
        self.index: str = "document_test"

        if not await self.client._client.indices.exists(index=self.index):
            await self.client._client.indices.create(index=self.index)

        self.logger: Logger = Logger()
        self.action_creator: ActionCreator = ActionCreator()
        self.query_builder: SearchQueryBuilder = SearchQueryBuilder()

        self.repo: TextDocumentRepository = TextDocumentRepository(
            client=self.client,
            search_query_builder=self.query_builder,
            action_creator=self.action_creator,
            logger=self.logger,
        )

        await self.client._client.index(
            index=self.index,
            id="1",
            document={"document_id": 1, "text": "This is a test document"},
        )
        await self.client._client.indices.refresh(index=self.index)

    async def asyncTearDown(self):
        await self.client._client.indices.delete(index=self.index)
        await self.client._client.close()

    async def test_get_documents(self):
        results: list[DocumentChunk] = await self.repo.get(
            "test",
            "document_test",
        )
        self.assertTrue(len(results) >= 1)
        self.assertIsInstance(results[0], DocumentChunk)
        self.assertEqual(results[0].document_id, 1)
        self.assertIn("test document", results[0].text)

    async def test_create_documents(self):
        chunks: list[tuple[str, str]] = [("1", "Some text for chunk")]

        await self.repo.create(
            document_id=2,
            semantic_chunks=chunks,
            index="document_test",
        )
        await self.client._client.indices.refresh(index=self.index)

        resp: ObjectApiResponse = await self.client._client.search(
            index="document_test",
            query={
                "bool": {
                    "must": [
                        {"term": {"document_id": 2}},
                        {"match": {"text": "Some text for chunk"}},
                    ],
                },
            },
        )

        hits: list[str] = resp["hits"]["hits"]

        self.assertEqual(len(hits), 1)

        source: dict[str, int] = hits[0]["_source"]
        self.assertEqual(source["document_id"], 2)
        self.assertEqual(source["text"], "Some text for chunk")
        
    async def test_delete_documents(self):
        chunks: list[tuple[str, str]] = [("1", "Chunk to delete")]
        await self.repo.create(
            document_id=3,
            semantic_chunks=chunks,
            index=self.index,
        )
        await self.client._client.indices.refresh(index=self.index)

        # Проверяем что документ существует
        resp_before: ObjectApiResponse = await self.client._client.search(
            index=self.index,
            query={
                "term": {"document_id": 3}
            },
        )
        self.assertTrue(len(resp_before["hits"]["hits"]) == 1)

        await self.repo.delete(document_id=3, index=self.index)
        await self.client._client.indices.refresh(index=self.index)

        resp_after: ObjectApiResponse = await self.client._client.search(
            index=self.index,
            query={
                "term": {"document_id": 3}
            },
        )
        self.assertEqual(len(resp_after["hits"]["hits"]), 0)
