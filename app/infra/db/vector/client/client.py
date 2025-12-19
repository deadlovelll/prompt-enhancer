import deal
from pgvector.psycopg import register_vector_async
from psycopg.rows import DictRow
from psycopg_pool import AsyncConnectionPool

from config.settings import settings
from infra.db.vector.repository.document.exceptions import DATABASE_EXCEPTIONS


class VectorDbClient:
    """
    Клиент для работы с PostgreSQL + pgvector.

    Предоставляет методы для инициализации соединения, 
    массовой вставки, поиска и выборки векторных представлений 
    документов.
    """

    def __init__(
        self,
    ) -> None:
        """
        Инициализация клиента.

        Настраивает DSN и максимальный размер пула соединений.
        """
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
        """
        Закрывает пул соединений.
        """
        if self.pool:
            await self.pool.close()

    @deal.raises(*DATABASE_EXCEPTIONS)
    async def create_batch(
        self,
        query: str,
        values: list[tuple[str, str, str, int]],
    ) -> None:
        """
        Выполняет массовую вставку данных в базу.

        Args:
            query (str): SQL-запрос для вставки.
            values (list[tuple[str, str, str, int]]): Список кортежей 
            значений для вставки.

        Returns:
            None

        Raises:
            DATABASE_EXCEPTIONS: В случае ошибок работы с базой данных.

        """
        async with self.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.executemany(query, values)

    @deal.raises(*DATABASE_EXCEPTIONS)
    async def search(
        self,
        query: str,
        *params,
    ) -> list[DictRow]:
        """
        Выполняет произвольный SQL-запрос и возвращает все результаты.

        Args:
            query (str): SQL-запрос.
            *params: Параметры запроса.

        Returns:
            list[DictRow]: Список строк результата запроса.

        Raises:
            DATABASE_EXCEPTIONS: В случае ошибок работы с базой данных.

        """
        async with self.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query)
                return await cur.fetchall()
