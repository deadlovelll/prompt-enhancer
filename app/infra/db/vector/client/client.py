from psycopg.rows import Row
from psycopg_pool import AsyncConnectionPool

from config.settings import settings
from infra.db.vector.client.load_pgvector import load_pgvector


class VectorDbClient:

    def __init__(
        self,
    ) -> None:

        self.dsn: str = settings.PGVECTOR_DSN
        self.pool_size: int = 1000

    async def startup(self):
        """
        Создает пул и регистрирует адаптеры на первом соединении
        """
        self.pool = AsyncConnectionPool(
            self.dsn,
            max_size=self.pool_size,
            open=False,
        )
        await self.pool.open()
        async with self.pool.connection() as conn:
            await load_pgvector(conn)

    async def shutdown(self) -> None:
        if self.pool:
            await self.pool.close()

    async def insert_vector(
        self,
        table: str,
        id_: int,
        vec: list[float],
    ) -> None:
        async with self.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    f"INSERT INTO {table} (id, embedding) VALUES (%s, %s)",
                    (id_, vec),
                )

    async def search(
        self,
        table: str,
        query_vec: list[float],
        limit: int = 5,
    ) -> Row:
        sql = f"""
            SELECT id, embedding <-> %s AS distance
            FROM {table}
            ORDER BY embedding <-> %s
            LIMIT %s
        """
        async with self.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.execute(sql, (query_vec, query_vec, limit))
                return await cur.fetchall()

    async def fetch(
        self,
        table: str,
        id_: int,
    ) -> Row:
        async with self.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    f"SELECT id, embedding FROM {table} WHERE id=%s",
                    (id_,),
                )
                return await cur.fetchone()
