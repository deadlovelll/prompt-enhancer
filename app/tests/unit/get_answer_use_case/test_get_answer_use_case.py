import unittest
from unittest.mock import AsyncMock, MagicMock
from types import SimpleNamespace

from application.prompts.services import ChunkRetriever
from application.prompts.services.aggregator import Aggregator
from application.prompts.use_cases import GetAnswerUseCase
from core.constants.user import UserRole
from domain.document_chunks.model.model import DocumentChunk
from domain.prompts.services import PromptFormatter
from domain.shared.exceptions import (
    DatabaseException,
    NoRelevantDataException,
    UnexpectedException,
)


class TestGetAnswerUseCase(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.mock_chunk_retriever: AsyncMock = AsyncMock(
            spec=ChunkRetriever,
        )
        self.mock_aggregator: AsyncMock = AsyncMock(spec=Aggregator)
        self.mock_fmt: MagicMock = MagicMock(spec=PromptFormatter)
        self.use_case: GetAnswerUseCase = GetAnswerUseCase(
            chunk_retriever=self.mock_chunk_retriever,
            aggregator=self.mock_aggregator,
            prompt_formatter=self.mock_fmt,
        )
        self.text_chunk: DocumentChunk = DocumentChunk(
            id="1",
            document_id=1,
            text="text chunk",
        )
        self.vector_chunk: DocumentChunk = DocumentChunk(
            id="2",
            document_id=2,
            text="vector chunk",
        )
        self.user = SimpleNamespace(id=1, role=UserRole.USER, access_level=100)

    async def test_execute_returns_aggregated_results(self):
        aggreagtor_return_value = [
            self.vector_chunk,
            self.text_chunk,
        ]
        self.mock_chunk_retriever.retrieve.return_value = (
            [self.vector_chunk],
            [self.text_chunk],
        )
        self.mock_aggregator.aggregate_results.return_value = (
            aggreagtor_return_value
        )
        self.mock_fmt.fmt.return_value = "TEST LLM-QUERY"
        result = await self.use_case.execute(self.user, "test query")
        self.mock_chunk_retriever.retrieve.assert_awaited_once_with(
            self.user,
            "test query",
        )
        self.mock_aggregator.aggregate_results.assert_awaited_once_with(
            [self.text_chunk],
            [self.vector_chunk],
            "test query",
        )
        self.mock_fmt.fmt.assert_called_once_with(aggreagtor_return_value)
        self.assertEqual(result, "TEST LLM-QUERY")

    async def test_execute_raises_no_relevant_data(self):
        self.mock_chunk_retriever.retrieve.return_value = ([], [])
        with self.assertRaises(NoRelevantDataException):
            await self.use_case.execute(self.user, "empty query")

    async def test_execute_propagates_database_exception(self):
        self.mock_chunk_retriever.retrieve.side_effect = DatabaseException()
        with self.assertRaises(DatabaseException):
            await self.use_case.execute(self.user, "db fail")

    async def test_execute_propagates_unexpected_exception(self):
        self.mock_chunk_retriever.retrieve.side_effect = UnexpectedException()
        with self.assertRaises(UnexpectedException):
            await self.use_case.execute(self.user, "unexpected fail")
