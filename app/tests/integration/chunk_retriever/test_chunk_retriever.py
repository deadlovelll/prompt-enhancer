# import unittest

# from infra.db.text.client import TextDbClient


# class TestChunkRetriever(unittest.IsolatedAsyncioTestCase):
    
#     async def asyncSetUp(self) -> None:
#         self.client: TextDbClient = TextDbClient()
#         await self.client.startup()

#         self.index: str = "test_index"
#         if not await self.client._client.indices.exists(index=self.index):
#             await self.client._client.indices.create(index=self.index)

#         await self.client._client.index(
#             index=self.index,
#             id="1",
#             document={"field": "value"}
#         )
#         await self.client._client.indices.refresh(index=self.index)
#         return await super().asyncSetUp()