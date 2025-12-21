import unittest
from unittest.mock import AsyncMock

from application.answers.services.chunk_retriever import ChunkRetriever
from domain.document_chunk.model import DocumentChunk


class TestChunkRetriever(unittest.IsolatedAsyncioTestCase):
    
    async def asyncSetUp(self):
        self.mock_text_searcher: AsyncMock = AsyncMock()
        self.mock_vector_searcher: AsyncMock = AsyncMock()
        
        self.retriever: ChunkRetriever = ChunkRetriever(
            vector_searcher=self.mock_vector_searcher,
            text_searcher=self.mock_text_searcher,
        )
    
    async def test_retrieve_returns_vector_and_text_docs(self):
        fake_text_docs = [DocumentChunk(id="1", text="text1", document_id=1)]
        fake_vector_docs = [DocumentChunk(id="2", text="vec1", document_id=1)]
        
        self.mock_text_searcher.retrieve.return_value = fake_text_docs
        self.mock_vector_searcher.retrieve.return_value = fake_vector_docs
        
        vector_docs, text_docs = await self.retriever.retrieve("query")
        
        self.mock_text_searcher.retrieve.assert_awaited_once_with("query")
        self.mock_vector_searcher.retrieve.assert_awaited_once_with("query")
        
        self.assertEqual(text_docs, fake_text_docs)
        self.assertEqual(vector_docs, fake_vector_docs)
    
    async def test_retrieve_empty_results(self):
        self.mock_text_searcher.retrieve.return_value = []
        self.mock_vector_searcher.retrieve.return_value = []
        
        vector_docs, text_docs = await self.retriever.retrieve("query")
        
        self.assertEqual(text_docs, [])
        self.assertEqual(vector_docs, [])