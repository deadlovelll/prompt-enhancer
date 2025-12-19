from pgvector.psycopg import register_vector_async
from psycopg.rows import DictRow
from psycopg_pool import AsyncConnectionPool

from config.settings import settings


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
        async def configure(conn):
            await register_vector_async(conn)

        self.pool = AsyncConnectionPool(
            self.dsn,
            max_size=self.pool_size,
            open=False,
            configure=configure,
        )
        await self.pool.open()

    async def shutdown(self) -> None:
        if self.pool:
            await self.pool.close()

    async def create(
        self,
        query: str,
        document_id: int,
        chunk_id: str,
        chunk_text: str,
        vectors: list[list[float]],
    ) -> None:

        async with self.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    query,
                    (
                        document_id,
                        chunk_id,
                        chunk_text,
                        vectors,
                    ),
                )

    async def search(
        self,
        query: str,
        *params,
    ) -> list[DictRow]:

        async with self.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query)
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
