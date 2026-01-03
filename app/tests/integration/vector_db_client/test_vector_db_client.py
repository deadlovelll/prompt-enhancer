import unittest
import uuid

import numpy as np
from psycopg.rows import DictRow

from infra.db.vector.client import VectorDbClient


class TestVectorDbClientIntegration(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self) -> None:
        self.client: VectorDbClient = VectorDbClient()
        await self.client.startup()

        async with self.client.pool.connection() as conn:
            await conn.execute("DELETE FROM documents")

    async def asyncTearDown(self) -> None:
        await self.client.shutdown()

    async def test_startup_creates_connection_pool(self):
        self.assertIsNotNone(self.client.pool)
        self.assertFalse(self.client.pool.closed)

    async def test_create_batch_and_search(self):
        insert_query: str = """
        INSERT INTO documents (id, content, embedding, document_id, 
        created_by, access_level)
        VALUES (%s, %s, %s, %s, %s, %s)
        """

        user_id: int = 1 
        first_id: str = str(uuid.uuid4())
        second_id: str = str(uuid.uuid4())

        values: list[tuple[str, str, list[float], int, int, int]] = [
            (
                first_id,
                "Hello world",
                np.array([0.1]*384).tolist(),
                1,
                user_id,
                100,
            ),
            (
                second_id,
                "Another document",
                np.array([0.1]*384).tolist(),
                1,
                user_id,
                100,
            ),
        ]

        await self.client.create_batch(insert_query, values)
        rows: list[DictRow] = await self.client.search(
            "SELECT id, content, document_id FROM documents ORDER BY id",
        )
        ids_in_db = {str(row[0]) for row in rows}
        contents_in_db = {row[1] for row in rows}

        self.assertEqual(len(rows), 2)
        self.assertIn("Hello world", contents_in_db)
        self.assertIn("Another document", contents_in_db)
        self.assertIn(first_id, ids_in_db)
        self.assertIn(second_id, ids_in_db)

    async def test_search_returns_empty_when_no_rows(self):
        rows: list[DictRow] = await self.client.search(
            "SELECT * FROM documents",
        )
        self.assertEqual(rows, [])

    async def test_shutdown_closes_pool(self):
        await self.client.shutdown()
        self.assertTrue(self.client.pool.closed)
