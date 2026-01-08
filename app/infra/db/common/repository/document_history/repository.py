import deal
from psycopg.rows import DictRow

from domain.document_uploads.model import DocumentUpload
from domain.shared.exceptions import DatabaseException, UnexpectedException
from domain.user.model import User
from infra.db.vector.client import VectorDbClient
from infra.db.vector.exceptions import VECTOR_DATABASE_EXCEPTIONS
from infra.db.common.query import (
    CreateDocumentHistoryQuery,
    DeleteDocumentHistoryQuery,
    ListDocumentHistoryQuery,
    DocumentHistoryTupleCreator,
)
from infra.logger import Logger
from infra.utils.object_mapper import ObjectMapper


class DocumentHistoryRepository:
    """
    Репозиторий для работы с историей документов в векторной базе 
    данных.

    Обеспечивает методы для:
    - записи истории загрузки документов,
    - получения списка истории документов,
    - удаления истории документа.

    Атрибуты:
        _client (VectorDbClient): Асинхронный клиент для работы с базой.
        _object_mapper (ObjectMapper): Маппер сырых данных в доменные 
        объекты.
        _list_query (ListDocumentHistoryQuery): Генератор запросов для 
        получения истории.
        _create_query (CreateDocumentHistoryQuery): Генератор запросов 
        для вставки истории.
        _delete_query (DeleteDocumentHistoryQuery): Генератор запросов 
        для удаления истории.
        _tuple_creator (DocumentHistoryTupleCreator): Преобразует данные
        в формат для вставки.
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
        list_query: ListDocumentHistoryQuery,
        create_query: CreateDocumentHistoryQuery,
        delete_query: DeleteDocumentHistoryQuery,
        tuple_creator: DocumentHistoryTupleCreator,
        logger: Logger,
    ) -> None:
        """
        Инициализация репозитория.

        Args:
            client (VectorDbClient): Клиент базы данных.
            object_mapper (ObjectMapper): Маппер для сырых данных.
            list_query (ListDocumentHistoryQuery): Генератор запросов 
            для чтения истории.
            create_query (CreateDocumentHistoryQuery): Генератор 
            запросов для записи истории.
            delete_query (DeleteDocumentHistoryQuery): Генератор 
            запросов для удаления истории.
            tuple_creator (DocumentHistoryTupleCreator): Преобразует 
            данные в формат для вставки.
            logger (Logger): Логгер для записи ошибок и информации.
        """
        # Клиент базы данных
        self._client: VectorDbClient = client
        # Маппер обьектов
        self._object_mapper: ObjectMapper = object_mapper
        # Класс для получения поискового запроса
        self._list_query: ListDocumentHistoryQuery = list_query
        # Класс для получения запроса записи
        self._create_query: CreateDocumentHistoryQuery = create_query
        # Класс для получения запроса удаления
        self._delete_query: DeleteDocumentHistoryQuery = delete_query
        # Класс для преобразования данных
        # в требуемый формат для базы
        self._tuple_creator: DocumentHistoryTupleCreator = tuple_creator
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
        document_name: str,
        access_level: int,
    ) -> None:
        """
        Создаёт запись о загрузке документа в базе данных.

        Args:
            user (User): Пользователь, загрузивший документ.
            document_id (int): Идентификатор документа.
            document_name (str): Название документа.
            access_level (int): Уровень доступа документа.

        Raises:
            DatabaseException: Если произошла ошибка при работе с базой 
            данных.
            UnexpectedException: Если произошла непредвиденная ошибка.
        """
        # Получаем значения кортежей для вставки
        # в базу данных
        values: list[tuple[int, str, str, str]] = (
            self._tuple_creator.create(
                user,
                document_id,
                document_name,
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
    async def get_list(
        self,
        user: User,
    ) -> list[DocumentUpload]:
        """
        Возвращает список истории документов для указанного 
        пользователя.

        Args:
            user (User): Пользователь, для которого формируется история.

        Returns:
            list[DocumentUpload]: Список объектов истории документов.

        Raises:
            DatabaseException: Если произошла ошибка при работе с базой 
            данных.
            UnexpectedException: Если произошла непредвиденная ошибка.
        """
        try:
            # Инициализируем список параметров
            params: list[str] = []
            # Получаем запрос для получения релевантных чанков
            query: str = self._list_query.get(user, params)
            # Получаем результаты из базы
            rows: list[DictRow] = await self._client.search(query, *params)
            # Создаем список доменных обьектов
            domain_document_uploads: list[DocumentUpload] = []
            # Проходимся по всем строкам
            for rank, row in enumerate(rows, start=1):
                # Распаковываем данные из записи
                (
                    id,
                    doc_id,
                    doc_name,
                    created_by,
                    access_level,
                    created_by_name,
                    created_at,
                ) = row
                # Собираем сырые данные из результаты
                raw_dict: dict[str, str | int] = {
                    "id": id,
                    "document_id": doc_id,
                    "document_name": doc_name,
                    "created_by": created_by,
                    "access_level": access_level,
                    "created_by_name": created_by_name,
                    "created_at": created_at,
                }
                # Мапим сырые данные в доменный обьект
                domain_document: DocumentUpload = (
                    self._object_mapper.map_from_raw(
                        raw_dict,
                        DocumentUpload,
                    )
                )
                # Добавляем обьект в список
                domain_document_uploads.append(domain_document)

            # Возвращаем результат
            return domain_document_uploads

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
        Удаляет запись истории документа.

        Args:
            user (User): Пользователь, производящий удаление.
            document_id (int): Идентификатор документа для удаления.

        Returns:
            bool: True, если удаление прошло успешно, иначе False.

        Raises:
            DatabaseException: Если произошла ошибка при работе с базой 
            данных.
            UnexpectedException: Если произошла непредвиденная ошибка.
        """
        try:
            # Инициализируем список с парамерами
            params: list[int | str] = [document_id]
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