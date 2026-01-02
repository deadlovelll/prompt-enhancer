# import unittest
# import uuid

# import numpy as np
# from psycopg.rows import DictRow

# from infra.db.vector.client import VectorDbClient


# class TestVectorDbClientIntegration(unittest.IsolatedAsyncioTestCase):

#     async def asyncSetUp(self) -> None:
#         self.client = VectorDbClient()
#         await self.client.startup()

#         async with self.client.pool.connection() as conn:
#             async with conn.cursor() as cur:
#                 await cur.execute("DELETE FROM test_documents")

#     async def asyncTearDown(self) -> None:
#         await self.client.shutdown()

#     async def test_startup_creates_connection_pool(self):
#         self.assertIsNotNone(self.client.pool)
#         self.assertFalse(self.client.pool.closed)

#     async def test_create_batch_and_search(self):
#         insert_query: str = """
#         INSERT INTO test_documents (id, content, embedding, document_id)
#         VALUES (%s, %s, %s, %s)
#         """

#         first_id: str = str(uuid.uuid4())
#         second_id: str = str(uuid.uuid4())

#         values: list[tuple[str, str, np.ndarray, int]] = [
#             (
#                 first_id,
#                 "Hello world",
#                 np.array([0.1]*384).tolist(),
#                 1,
#             ),
#             (
#                 second_id,
#                 "Another document",
#                 np.array([0.1]*384).tolist(),
#                 1,
#             ),
#         ]

#         await self.client.create_batch(insert_query, values)
#         rows: list[DictRow] = await self.client.search(
#             "SELECT id, content, document_id FROM test_documents ORDER BY id",
#         )

#         self.assertEqual(len(rows), 2)
#         self.assertEqual(str(rows[0][0]), first_id)
#         self.assertEqual(rows[0][1], "Hello world")
#         self.assertEqual(str(rows[1][0]), second_id)
#         self.assertEqual(rows[1][1], "Another document")

#     async def test_search_returns_empty_when_no_rows(self):
#         rows: list[DictRow] = await self.client.search(
#             "SELECT * FROM test_documents",
#         )
#         self.assertEqual(rows, [])

#     async def test_shutdown_closes_pool(self):
#         await self.client.shutdown()
#         self.assertTrue(self.client.pool.closed)
