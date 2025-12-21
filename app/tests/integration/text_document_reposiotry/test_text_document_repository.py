# import unittest

# from infra.db.text.client.client import TextDbClient
# from infra.db.text.repository.document.repository import TextDocumentRepository
# from infra.db.text.repository.document.query import ActionCreator, SearchQueryBuilder
# from infra.logger import Logger
# from domain.document_chunk.model.model import DocumentChunk

# class TestTextDocumentRepositoryIntegration(unittest.IsolatedAsyncioTestCase):

#     async def asyncSetUp(self):
#         self.client: TextDbClient = TextDbClient()
#         await self.client.startup()
#         self.index: str = "document_test"
        
#         if not await self.client._client.indices.exists(index=self.index):
#             await self.client._client.indices.create(index=self.index)
        
#         self.logger: Logger = Logger()
#         self.action_creator: ActionCreator = ActionCreator()
#         self.query_builder: SearchQueryBuilder = SearchQueryBuilder()
        
#         self.repo: TextDocumentRepository = TextDocumentRepository(
#             client=self.client,
#             search_query_builder=self.query_builder,
#             action_creator=self.action_creator,
#             logger=self.logger
#         )

#         await self.client._client.index(
#             index=self.index,
#             id="1",
#             document={"document_id": 1, "text": "This is a test document"}
#         )
#         await self.client._client.indices.refresh(index=self.index)

#     async def asyncTearDown(self):
#         await self.client._client.indices.delete(index=self.index)
#         await self.client._client.close()

#     async def test_get_documents(self):
#         results: list[DocumentChunk] = await self.repo.get("test")
#         self.assertTrue(len(results) >= 1)
#         self.assertIsInstance(results[0], DocumentChunk)
#         self.assertEqual(results[0].document_id, 1)
#         self.assertIn("test document", results[0].text)

#     async def test_create_documents(self):
#         chunks: list[tuple[str, str]] = [("1", "Some text for chunk")]
#         await self.repo.create(document_id=2, semantic_chunks=chunks)
#         await self.client._client.indices.refresh(index=self.index)
#         doc = await self.client._client.get(index=self.index, id="2_1")
#         self.assertEqual(doc["_source"]["text"], "Some text for chunk")