import unittest
from unittest.mock import AsyncMock
from types import SimpleNamespace

from application.prompts.services.chunk_retriever import ChunkRetriever
from core.constants.user import UserRole
from domain.document_chunks.model import DocumentChunk


class TestChunkRetriever(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.mock_text_searcher: AsyncMock = AsyncMock()
        self.mock_vector_searcher: AsyncMock = AsyncMock()

        self.retriever: ChunkRetriever = ChunkRetriever(
            vector_searcher=self.mock_vector_searcher,
            text_searcher=self.mock_text_searcher,
        )
        self.user: SimpleNamespace = SimpleNamespace(
            id=1, 
            role=UserRole.ADMINISTRATOR,
            access_level=100,
        )

    async def test_retrieve_returns_vector_and_text_docs(self):
        fake_text_docs: list[DocumentChunk] = [
            DocumentChunk(id="1", text="text1", document_id=1)
        ]
        fake_vector_docs: list[DocumentChunk] = [
            DocumentChunk(id="2", text="vec1", document_id=1)
        ]

        self.mock_text_searcher.retrieve.return_value = fake_text_docs
        self.mock_vector_searcher.retrieve.return_value = fake_vector_docs

        vector_docs, text_docs = await self.retriever.retrieve(
            self.user,
            "query",
        )

        self.mock_text_searcher.retrieve.assert_awaited_once_with(
            self.user, 
            "query",
        )
        self.mock_vector_searcher.retrieve.assert_awaited_once_with(
            self.user,
            "query",
        )

        self.assertEqual(text_docs, fake_text_docs)
        self.assertEqual(vector_docs, fake_vector_docs)

    async def test_retrieve_empty_results(self):
        self.mock_text_searcher.retrieve.return_value = []
        self.mock_vector_searcher.retrieve.return_value = []

        vector_docs, text_docs = await self.retriever.retrieve(
            self.user,
            "query",
        )

        self.assertEqual(text_docs, [])
        self.assertEqual(vector_docs, [])
