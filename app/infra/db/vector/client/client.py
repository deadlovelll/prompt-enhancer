import deal
from pgvector.psycopg import register_vector_async, Vector
from psycopg.rows import DictRow
from psycopg_pool import AsyncConnectionPool

from config.settings import settings
from infra.db.vector.exceptions import VECTOR_DATABASE_EXCEPTIONS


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
        self.pool_size: int = settings.PGVECTOR_POOL_SIZE

    @deal.raises(*VECTOR_DATABASE_EXCEPTIONS)
    async def startup(self):
        """
        Инициализирует пул соединений с PostgreSQL и регистрирует 
        адаптеры pgvector.

        На первом соединении выполняется регистрация векторного типа 
        через `register_vector_async`, что позволяет работать с типом 
        `vector` в PostgreSQL.

        После вызова этого метода клиент готов к выполнению запросов к 
        базе данных.

        Raises:
            VECTOR_DATABASE_EXCEPTIONS: В случае ошибок при создании 
            пула или регистрации адаптеров в базе данных.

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

    @deal.raises(*VECTOR_DATABASE_EXCEPTIONS)
    async def shutdown(self) -> None:
        """
        Закрывает пул соединений с базой данных.

        Этот метод корректно завершает все открытые соединения и 
        освобождает ресурсы.
        После его вызова клиент больше не может выполнять запросы до 
        нового вызова `startup`.

        Raises:
            VECTOR_DATABASE_EXCEPTIONS: В случае ошибок при закрытии 
            пула соединений.

        """
        if self.pool:
            await self.pool.close()

    @deal.raises(*VECTOR_DATABASE_EXCEPTIONS)
    async def create_batch(
        self,
        query: str,
        values: list[tuple[str, str, Vector, int, int, int]],
    ) -> None:
        """
        Выполняет массовую вставку данных в базу.

        Args:
            query (str): SQL-запрос для вставки.
            values (list[tuple[str, str, Vector, int, int, int]]): 
            Список кортежей значений для вставки.

        Returns:
            None

        Raises:
            VECTOR_DATABASE_EXCEPTIONS: В случае ошибок работы с базой 
            данных.

        """
        async with self.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.executemany(query, values)
                await conn.commit()

    @deal.raises(*VECTOR_DATABASE_EXCEPTIONS)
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
            VECTOR_DATABASE_EXCEPTIONS: В случае ошибок работы с базой 
            данных.

        """
        async with self.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query, params)
                return await cur.fetchall()

    @deal.raises(*VECTOR_DATABASE_EXCEPTIONS)
    async def delete(
        self,
        query: str,
        params,
    ) -> bool:
        """
        Выполняет SQL-запрос на удаление данных из базы PostgreSQL.

        Метод предназначен для выполнения операций `DELETE` (а также
        других модифицирующих запросов), которые не возвращают 
        результат. После выполнения запроса изменения фиксируются с 
        помощью `commit`.

        Args:
            query (str): SQL-запрос на удаление данных.
            *params: Параметры запроса, подставляемые в SQL-выражение.

        Returns:
            None

        Raises:
            VECTOR_DATABASE_EXCEPTIONS: В случае ошибок выполнения
            SQL-запроса, работы с соединением или фиксации транзакции.

        """
        async with self.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query, params)
                row = await cur.fetchone()
                await conn.commit()
            
            return row is not None
