import unittest

from infra.db.text.client import TextDbClient


class TestChunkRetrieverIntegration(unittest.IsolatedAsyncioTestCase):
    
    async def asyncSetUp(self) -> None:
        self.text_client: TextDbClient = TextDbClient()
        await self.text_client.startup()

        self.index: str = "test_index"
        if not await self.text_client._client.indices.exists(index=self.index):
            await self.text_client._client.indices.create(index=self.index)

        await self.text_client._client.index(
            index=self.index,
            id="1",
            document={"field": "value"}
        )
        await self.text_client._client.indices.refresh(index=self.index)
        return await super().asyncSetUp()