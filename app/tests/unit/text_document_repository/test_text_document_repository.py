import unittest
from uuid import uuid4
from unittest.mock import AsyncMock, Mock

from elastic_transport._models import ApiResponseMeta, HttpHeaders, NodeConfig
from elasticsearch import BadRequestError

from domain.document_chunks.model import DocumentChunk
from domain.shared.exceptions import DatabaseException, UnexpectedException
from infra.db.text.client import TextDbClient
from infra.db.text.query import (
    ActionCreator,
    SearchQueryBuilder,
)
from infra.db.text.repository.document.repository import TextDocumentRepository
from infra.logger import Logger


class TestTextDocumentRepository(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self) -> None:
        self.mock_client: AsyncMock = AsyncMock(spec=TextDbClient)
        self.mock_logger: Mock = Mock(spec=Logger)
        self.mock_action_creator: Mock = Mock(spec=ActionCreator)
        self.mock_query_builder: Mock = Mock(spec=SearchQueryBuilder)
        self.repo: TextDocumentRepository = TextDocumentRepository(
            client=self.mock_client,
            search_query_builder=self.mock_query_builder,
            action_creator=self.mock_action_creator,
            logger=self.mock_logger,
        )
        
    async def test_create_success(self) -> None:
        self.mock_action_creator.create.return_value = [{"_op_type": "index"}]
        self.mock_client.bulk_index.return_value = {"success": "success"}
        result = await self.repo.create(
            1, 
            [(str(uuid4()), "abracadabra")], 
        )
        self.assertEqual(result, None)

    async def test_create_raises_database_exception(self):
        self.mock_action_creator.create.return_value = [{"_op_type": "index"}]
        self.mock_client.bulk_index.side_effect = BadRequestError(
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
        with self.assertRaises(DatabaseException):
            await self.repo.create(
                document_id=1,
                semantic_chunks=[("1", "text")],
            )
        self.mock_logger.error.assert_called_once()
        
    async def test_create_raises_unexpected_exception(self):
        self.mock_client.bulk_index.side_effect = Exception()
        with self.assertRaises(UnexpectedException):
            await self.repo.create(
                document_id=1,
                semantic_chunks=[("1", "text")],
            )
        self.mock_logger.exception.assert_called_once()

    async def test_get_raises_unexpected_exception(self):
        self.mock_query_builder.build.return_value = {}
        self.mock_client.search.side_effect = Exception("ES error")
        with self.assertRaises(UnexpectedException):
            await self.repo.get("query")
        self.mock_logger.exception.assert_called_once()
        
    async def test_get_raises_database_exception(self):
        self.mock_query_builder.build.return_value = {}
        exception: BadRequestError = BadRequestError(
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
        self.mock_client.search.side_effect = exception
        with self.assertRaises(DatabaseException):
            await self.repo.get("query")
        self.mock_logger.error.assert_called_once()

    async def test_get_returns_chunks(self):
        hits: dict[
            str,
            dict[str, list[dict[str, str | float | dict[str, str| int]]]],
        ]
        hits = {
            "hits": {
                "hits": [
                    {
                        "_id": "1",
                        "_source": {
                            "document_id": 1,
                            "text": "hello",
                        },
                        "_score": 1.0,
                    },
                ],
            },
        }
        self.mock_query_builder.build.return_value = {}
        self.mock_client.search.return_value = hits
        chunks: list[DocumentChunk] = await self.repo.get("query")
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0].text, "hello")
