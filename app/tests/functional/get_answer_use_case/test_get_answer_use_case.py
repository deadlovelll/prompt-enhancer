import unittest
from unittest.mock import AsyncMock
from domain.document_chunk.model.model import DocumentChunk
from domain.shared.exceptions import (
    DatabaseException, 
    NoRelevantDataException, 
    UnexpectedException,
)
from application.answers.use_cases import GetAnswerUseCase
from application.answers.services.aggregator import Aggregator
from application.answers.services import ChunkRetriever


class TestGetAnswerUseCase(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.mock_chunk_retriever: AsyncMock = AsyncMock(
            spec=ChunkRetriever,
        )
        self.mock_aggregator: AsyncMock = AsyncMock(spec=Aggregator)
        self.use_case: GetAnswerUseCase = GetAnswerUseCase(
            chunk_retriever=self.mock_chunk_retriever,
            aggregator=self.mock_aggregator,
        )
        self.text_chunk: DocumentChunk = DocumentChunk(
            id=1, 
            document_id=1, 
            text="text chunk",
        )
        self.vector_chunk: DocumentChunk = DocumentChunk(
            id=2, 
            document_id=2, 
            text="vector chunk",
        )

    async def test_execute_returns_aggregated_results(self):
        self.mock_chunk_retriever.retrieve.return_value = (
            [self.vector_chunk], 
            [self.text_chunk],
        )
        self.mock_aggregator.aggregate_results.return_value = [
            self.vector_chunk, 
            self.text_chunk,
        ]
        result = await self.use_case.execute("test query")
        self.mock_chunk_retriever.retrieve.assert_awaited_once_with(
            "test query",
        )
        self.mock_aggregator.aggregate_results.assert_awaited_once_with(
            [self.text_chunk],
            [self.vector_chunk],
            "test query"
        )
        self.assertEqual(result, [self.vector_chunk, self.text_chunk])

    async def test_execute_raises_no_relevant_data(self):
        self.mock_chunk_retriever.retrieve.return_value = ([], [])
        with self.assertRaises(NoRelevantDataException):
            await self.use_case.execute("empty query")

    async def test_execute_propagates_database_exception(self):
        self.mock_chunk_retriever.retrieve.side_effect = DatabaseException()
        with self.assertRaises(DatabaseException):
            await self.use_case.execute("db fail")

    async def test_execute_propagates_unexpected_exception(self):
        self.mock_chunk_retriever.retrieve.side_effect = UnexpectedException()
        with self.assertRaises(UnexpectedException):
            await self.use_case.execute("unexpected fail")
