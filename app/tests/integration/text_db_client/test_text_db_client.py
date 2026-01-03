import unittest

from elastic_transport import ObjectApiResponse

from infra.db.text.client import TextDbClient
from infra.db.text.query import ElasticQuery


class TestTextDbClientIntegration(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.client: TextDbClient = TextDbClient()
        await self.client.startup()

        self.index: str = "test_index"
        if not await self.client._client.indices.exists(index=self.index):
            await self.client._client.indices.create(index=self.index)

        await self.client._client.index(
            index=self.index,
            id="1",
            document={"field": "value"},
        )
        await self.client._client.indices.refresh(index=self.index)

    async def asyncTearDown(self):
        await self.client._client.indices.delete(index=self.index)
        await self.client._client.close()

    async def test_search(self):
        query: ElasticQuery = ElasticQuery({"query": {"match_all": {}}})
        response: ObjectApiResponse = await self.client.search(
            self.index,
            query,
        )
        self.assertGreaterEqual(len(response["hits"]["hits"]), 1)

    async def test_update(self):
        response: ObjectApiResponse = await self.client.update(
            index=self.index,
            id="1",
            fields={"field": "new_value"},
        )
        self.assertIn("_shards", response)
        doc: ObjectApiResponse = await self.client._client.get(
            index=self.index,
            id="1",
        )
        self.assertEqual(doc["_source"]["field"], "new_value")

    async def test_bulk_index(self):
        actions: list[dict[str, str | dict[str, str]]] = [
            {
                "_op_type": "index",
                "_index": self.index,
                "_id": "2",
                "_source": {"field": "bulk"},
            },
            {
                "_op_type": "index",
                "_index": self.index,
                "_id": "3",
                "_source": {"field": "bulk"},
            },
        ]
        success, errors = await self.client.bulk_index(actions)
        self.assertEqual(success, 2)
        self.assertEqual(errors, [])

        await self.client._client.indices.refresh(index=self.index)
        doc2: ObjectApiResponse = await self.client._client.get(
            index=self.index,
            id="2",
        )
        self.assertEqual(doc2["_source"]["field"], "bulk")

    async def test_delete_by_field(self):
        await self.client._client.index(
            index=self.index,
            id="delete_test",
            document={"field": "to_delete"},
        )
        await self.client._client.indices.refresh(index=self.index)

        doc_before: ObjectApiResponse = await self.client._client.get(
            index=self.index,
            id="delete_test",
        )
        self.assertEqual(doc_before["_source"]["field"], "to_delete")
        query: dict[str, dict[str, str]] = {"term": {"field": "to_delete"}}

        response: ObjectApiResponse = await self.client.delete(
            index=self.index,
            query=query,
        )
        self.assertIn("deleted", response)

        await self.client._client.indices.refresh(index=self.index)

        resp_after: ObjectApiResponse = await self.client._client.search(
            index=self.index,
            query={"term": {"field": "to_delete"}},
        )
        self.assertEqual(len(resp_after["hits"]["hits"]), 0)
