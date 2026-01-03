import unittest
from unittest.mock import AsyncMock, patch

from elastic_transport import ObjectApiResponse
from elastic_transport._models import ApiResponseMeta, HttpHeaders, NodeConfig
from elasticsearch import BadRequestError

from core.constants.user import UserRole
from domain.user.model import User
from domain.document_chunks.model.model import DocumentChunk
from domain.shared.exceptions import DatabaseException, UnexpectedException
from infra.db.text.client.client import TextDbClient
from infra.db.text.query import (
    ActionCreator,
    SearchQueryBuilder,
    TextDeleteQuery,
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
        self.delete_query: TextDeleteQuery = TextDeleteQuery()

        self.repo: TextDocumentRepository = TextDocumentRepository(
            client=self.client,
            search_query_builder=self.query_builder,
            action_creator=self.action_creator,
            delete_query=self.delete_query,
            logger=self.logger,
        )
        self.user = User(
            id=1,
            name="John Doe",
            email="admin@email.com",
            access_level=100,
            role=UserRole.ADMINISTRATOR,
        )
        self.exception = BadRequestError(
            message="message",
            body={"body": "body"},
            meta=ApiResponseMeta(
                status=500,
                http_version="http/1.1",
                duration=1.0,
                headers=HttpHeaders(),
                node=NodeConfig(scheme="", host="", port=111000),
            ),
        )

        await self.client._client.index(
            index=self.index,
            id="1",
            document={
                "document_id": 1, 
                "text": "This is a test document",
                "created_by": 1,
                "access_level": 100,
            },
        )
        await self.client._client.indices.refresh(index=self.index)

    async def asyncTearDown(self):
        await self.client._client.indices.delete(index=self.index)
        await self.client._client.close()

    async def test_get_documents(self):
        results: list[DocumentChunk] = await self.repo.get(
            self.user,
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
            user=self.user,
            document_id=2,
            semantic_chunks=chunks,
            index="document_test",
            access_level=100,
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
            user=self.user,
            document_id=3,
            semantic_chunks=chunks,
            index=self.index,
            access_level=100,
        )
        await self.client._client.indices.refresh(index=self.index)

        resp_before: ObjectApiResponse = await self.client._client.search(
            index=self.index,
            query={
                "term": {"document_id": 3},
            },
        )
        self.assertTrue(len(resp_before["hits"]["hits"]) == 1)

        await self.repo.delete(self.user, document_id=3, index=self.index)
        await self.client._client.indices.refresh(index=self.index)

        resp_after: ObjectApiResponse = await self.client._client.search(
            index=self.index,
            query={
                "term": {"document_id": 3},
            },
        )
        self.assertEqual(len(resp_after["hits"]["hits"]), 0)
        
    async def test_delete_other_users_document_does_nothing(self):
        await self.client._client.index(
            index=self.index,
            id="99",
            document={
                "document_id": 99,
                "text": "Документ другого пользователя",
                "created_by": 999,  
                "access_level": 100,
            },
        )
        await self.client._client.indices.refresh(index=self.index)
        normal_user = User(
            id=1,
            name="Normal User",
            email="normal@email.com",
            access_level=100,
            role=UserRole.USER,  
        )

        await self.repo.delete(
            user=normal_user,
            document_id=99,
            index=self.index,
        )

        resp = await self.client._client.search(
            index=self.index,
            query={"term": {"document_id": 99}},
        )
        self.assertEqual(len(resp["hits"]["hits"]), 1)
        self.assertEqual(resp["hits"]["hits"][0]["_source"]["created_by"], 999)

    async def test_create_raises_database_exception_patch(self):
        chunks = [("1", "Text")]
        with patch(
            "infra.db.text.client.TextDbClient.bulk_index",
            new=AsyncMock(side_effect=self.exception),
        ), self.assertRaises(DatabaseException):
            await self.repo.create(
                user=self.user, 
                document_id=10, 
                semantic_chunks=chunks,
                access_level=100,
            )

    async def test_get_raises_database_exception_patch(self):
        with patch(
            "infra.db.text.client.TextDbClient.search",
            new=AsyncMock(side_effect=self.exception),
        ), self.assertRaises(DatabaseException):
            await self.repo.get(self.user, text="any text", index=self.index)

    async def test_delete_raises_database_exception_patch(self):
        with patch(
            "infra.db.text.client.TextDbClient.delete",
            new=AsyncMock(side_effect=self.exception),
        ), self.assertRaises(DatabaseException):
            await self.repo.delete(self.user, document_id=123, index=self.index)

    async def test_get_raises_unexpected_exception_patch(self):
        with patch(
            "infra.db.text.client.TextDbClient.search",
            new=AsyncMock(side_effect=ValueError("fail")),
        ), self.assertRaises(UnexpectedException):
            await self.repo.get(self.user, text="any text", index=self.index)
