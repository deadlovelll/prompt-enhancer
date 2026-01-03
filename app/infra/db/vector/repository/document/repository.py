import deal
from pgvector.psycopg import Vector
from psycopg.rows import DictRow

from domain.document_chunks.model.model import DocumentChunk
from domain.shared.exceptions import DatabaseException, UnexpectedException
from domain.user.model import User
from infra.db.vector.client import VectorDbClient
from infra.db.vector.exceptions import VECTOR_DATABASE_EXCEPTIONS
from infra.db.vector.query import (
    CreateDocumentChunkQuery,
    DeleteQuery,
    ListDocumentsQuery,
    TupleCreator,
)
from infra.logger import Logger
from infra.utils.object_mapper import ObjectMapper


class VectorDocumentRepository:
    """
    Репозиторий для работы с документами в векторной базе данных.

    Обеспечивает запись семантических чанков документов и 
    поиск релевантных документов по векторным представлениям.

    Атрибуты:
        _client (VectorDbClient): Асинхронный клиент для работы с базой.
        _object_mapper (ObjectMapper): Маппер сырых данных в доменные 
        объекты.
        _list_query (ListDocumentsQuery): Генератор запросов для поиска 
        документов.
        _create_query (CreateDocumentChunkQuery): Генератор запросов для
        вставки данных.
        _tuple_creator (TupleCreator): Преобразует данные в формат, 
        пригодный для вставки.
        _logger (Logger): Логгер для записи ошибок и информации.
    """

    # Слоты для экономии памяти
    __slots__ = (
        "_client",
        "_create_query",
        "_delete_query",
        "_list_query",
        "_logger",
        "_object_mapper",
        "_tuple_creator",
    )

    def __init__(
        self,
        client: VectorDbClient,
        object_mapper: ObjectMapper,
        list_query: ListDocumentsQuery,
        create_query: CreateDocumentChunkQuery,
        delete_query: DeleteQuery,
        tuple_creator: TupleCreator,
        logger: Logger,
    ) -> None:

        # Клиент базы данных
        self._client: VectorDbClient = client
        # Маппер обьектов
        self._object_mapper: ObjectMapper = object_mapper
        # Класс для получения поискового запроса
        self._list_query: ListDocumentsQuery = list_query
        # Класс для получения запроса записи
        self._create_query: CreateDocumentChunkQuery = create_query
        # Класс для получения запрос удаления
        self._delete_query: DeleteQuery = delete_query
        # Класс для преобразования данных
        # в требуемый формат для базы
        self._tuple_creator: TupleCreator = tuple_creator
        # Модуль логгера
        self._logger: Logger = logger

    @deal.raises(
        DatabaseException,
        UnexpectedException,
    )
    async def create(
        self,
        user: User,
        document_id: int,
        semantic_chunks: list[tuple[str, str]],
        vectors: list[list[float]],
        access_level: int,
    ) -> None:
        """
        Вставляет семантические чанки документа в базу данных.

        Args:
            document_id (int): Идентификатор документа.
            semantic_chunks (list[tuple[str, str]]): Список кортежей 
            (chunk_id, chunk_content).
            vectors (list[list[float]]): Список векторных представлений 
            для каждого чанка.

        Raises:
            DatabaseException: Если возникла ошибка на уровне базы 
            данных (например, нарушение целостности).
            UnexpectedException: Если произошла непредвиденная ошибка 
            при работе с базой.

        """
        # Получаем значения кортежей для вставки
        # в базу данных
        values: list[tuple[str, str, Vector, int, int, int]] = (
            self._tuple_creator.create(
                user,
                semantic_chunks,
                vectors,
                document_id,
                access_level,
            )
        )
        try:
            # Получаем запрос для записи чанка в базу
            query: str = self._create_query.get()
            # Выполянем запрос
            await self._client.create_batch(query, values)

        # Логируем ошибку, связанные с базой данных,
        # и ререйзим ее в доменную
        except VECTOR_DATABASE_EXCEPTIONS as e:
            self._logger.error(
                "Произошла ошибка при записи в базу данных."
                f"Текст ошибки: {e}",
            )
            raise DatabaseException()

        # Логируем неождианную ошибку,
        # и ререйзим ее в доменную
        except Exception as e:
            self._logger.exception(
                "Произошла неождианная ошибка при записи в базу данных."
                f"Текст ошибки: {e}",
            )
            raise UnexpectedException()

    @deal.raises(
        DatabaseException,
        UnexpectedException,
    )
    async def get(
        self,
        user: User,
        vectors: list[list[float]],
    ) -> list[DocumentChunk]:
        """
        Находит релевантные документные чанки по векторным 
        представлениям.

        Args:
            vectors (list[list[float]]): Список векторов для поиска 
            релевантных документов.

        Returns:
            list[DocumentChunk]: Список доменных объектов DocumentChunk, 
            упорядоченных по релевантности (vec_rank).

        Raises:
            DatabaseException: Если возникла ошибка на уровне базы 
            данных при поиске.
            UnexpectedException: Если произошла непредвиденная ошибка 
            при работе с базой.

        """
        try:
            # Получаем запрос для получения релевантных чанков
            query: str = self._list_query.get(vectors)
            # Собираем вектора в допустимый для pgvector формат
            params: list[Vector | int] = [Vector(vec) for vec in vectors]
            # Добавляем параметр с уровнем доступа пользователя
            params.append(user.access_level)
            # Получаем результаты из базы
            rows: list[DictRow] = await self._client.search(query, *params)
            # Создаем список доменных обьектов
            domain_documents: list[DocumentChunk] = []
            # Проходимся по всем строкам
            for rank, row in enumerate(rows, start=1):
                doc_id, document_id, content, distance = row
                # Собираем сырые данные из результаты
                raw_dict = {
                    "id": str(doc_id),
                    "document_id": document_id,
                    "text": content,
                    "vec_distance": distance,
                    "vec_rank": rank,
                }
                # Мапим сырые данные в доменный обьект
                domain_document: DocumentChunk = (
                    self._object_mapper.map_from_raw(
                        raw_dict,
                        DocumentChunk,
                    )
                )
                # Добавляем обьект в список
                domain_documents.append(domain_document)

            # Возвращаем результат
            return domain_documents

        # Логируем ошибку, связанные с базой данных,
        # и ререйзим ее в доменную
        except VECTOR_DATABASE_EXCEPTIONS as e:
            self._logger.error(
                "Произошла ошибка при чтении из базы данных."
                f"Текст ошибки: {e}",
            )
            raise DatabaseException()

        # Логируем неождианную ошибку,
        # и ререйзим ее в доменную
        except Exception as e:
            self._logger.exception(
                "Произошла неождианная ошибка при чтении из базы данных."
                f"Текст ошибки: {e}",
            )
            raise UnexpectedException()

    @deal.raises(
        DatabaseException,
        UnexpectedException,
    )
    async def delete(
        self,
        user: User,
        document_id: int,
    ) -> bool:
        """
        Удаляет все семантические чанки, связанные с указанным 
        документом, из векторной базы данных.

        Метод выполняет каскадное удаление всех записей, относящихся
        к документу с заданным `document_id`. Используется, например,
        при удалении или переиндексации документа.

        Args:
            document_id (int): Идентификатор документа, для которого
            необходимо удалить все связанные чанки.

        Returns:
            None

        Raises:
            DatabaseException: Если произошла ошибка на уровне базы
            данных при выполнении операции удаления.
            UnexpectedException: Если возникла непредвиденная ошибка
            при работе с базой данных.

        """
        try:
            # Инициализируем список с парамерами
            params: list[int] = [document_id]
            # Получаем запрос для удаления всех чанков,
            # связанных с документом
            query: str = self._delete_query.get(user, params)
            # Удаляем все чанки из базы
            return await self._client.delete(query, params)

        # Логируем ошибку, связанные с базой данных,
        # и ререйзим ее в доменную
        except VECTOR_DATABASE_EXCEPTIONS as e:
            self._logger.error(
                "Произошла ошибка при удалении из базы данных."
                f"Текст ошибки: {e}",
            )
            raise DatabaseException()

        # Логируем неождианную ошибку,
        # и ререйзим ее в доменную
        except Exception as e:
            self._logger.exception(
                "Произошла неождианная ошибка при удалении из базы данных."
                f"Текст ошибки: {e}",
            )
            raise UnexpectedException()
