import deal
from pgvector.psycopg import register_vector_async
from psycopg.rows import DictRow
from psycopg_pool import AsyncConnectionPool

from config.settings import settings
from infra.db.vector.repository.document.exceptions import DATABASE_EXCEPTIONS


class VectorDbClient:

    def __init__(
        self,
    ) -> None:

        self.dsn: str = settings.PGVECTOR_DSN
        self.pool_size: int = 1000

    @deal.raises(*DATABASE_EXCEPTIONS)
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

    @deal.raises(*DATABASE_EXCEPTIONS)
    async def shutdown(self) -> None:
        if self.pool:
            await self.pool.close()

    @deal.raises(*DATABASE_EXCEPTIONS)
    async def create_batch(
        self,
        query: str,
        values: list[tuple[str, str, str, int]],
    ) -> None:

        async with self.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.executemany(query, values)

    @deal.raises(*DATABASE_EXCEPTIONS)
    async def search(
        self,
        query: str,
        *params,
    ) -> list[DictRow]:

        async with self.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query)
                return await cur.fetchall()

    @deal.raises(*DATABASE_EXCEPTIONS)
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
