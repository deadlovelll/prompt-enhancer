import deal
from elastic_transport import ObjectApiResponse
from elasticsearch import (
    ApiError,
    AsyncElasticsearch,
    BadRequestError,
    ConflictError,
    ConnectionError,
    ConnectionTimeout,
    NotFoundError,
    RequestError,
)

from config.settings import settings
from infra.db.text.repository.document.query import ElasticQuery


class TextDbClient:
    """
    Клиент для работы с Elasticsearch.

    Предоставляет методы для поиска, индексации, 
    удаления и обновления документов.
    """

    __slots__ = ("_client")

    def __init__(
        self,
    ) -> None:
        """
        Инициализация клиента Elasticsearch.

        Args:
            url (str): URL сервера Elasticsearch.
            username (str): Имя пользователя для basic auth.
            password (str): Пароль для basic auth.

        """
        self._client: AsyncElasticsearch

    async def startup(self) -> None:
        self._client: AsyncElasticsearch = AsyncElasticsearch(
            hosts=[settings.ELASTISEARCH_URL],
            basic_auth=(
                settings.ELASTISEARCH_USERNAME,
                settings.ELASTISEARCH_PASSWORD,
            ),
        )

    @deal.raises(
        NotFoundError,
        RequestError,
        ApiError,
        ConnectionError,
        ConnectionTimeout,
        ValueError,
        TypeError,
    )
    async def search(
        self,
        index: str,
        query: ElasticQuery,
        size: int = 10,
    ) -> ObjectApiResponse:
        """
        Поиск документов в указанном индексе.

        Args:
            index (str): Название индекса.
            query (ElasticQuery): Тело запроса Elasticsearch DSL.
            size (int, optional): Максимальное количество 
            возвращаемых документов. Defaults to 10.

        Returns:
            ObjectApiResponse: Результат поиска.

        Raises:
            NotFoundError: Если индекс не найден.
            RequestError: Если запрос некорректный.
            ApiError: Любые другие ошибки Elasticsearch.
            ConnectionError: Ошибка соединения.
            ConnectionTimeout: Таймаут соединения.
            ValueError, TypeError: Ошибки некорректных аргументов.

        """
        return await self._client.search(
            # Коллекция в которой лежит информация
            index=index,
            # Сам запрос в базу данных
            query=query["query"],
            # Количество требуемых реузльтатов - 5
            size=5,
            # Ставим максимально допустимое время на запрос
            timeout="200ms",
            # Отключает подсчет найденных документов
            track_total_hits=False,
        )

    @deal.raises(
        RequestError,
        BadRequestError,
        NotFoundError,
        ApiError,
        ConnectionError,
        ConnectionTimeout,
        ValueError,
        TypeError,
    )
    async def index(
        self,
        index: str,
        id: str,
        doc: dict,
    ) -> ObjectApiResponse:
        """
        Индексация (создание или обновление) документа в 
        Elasticsearch.

        Args:
            index (str): Название индекса.
            id (str): Идентификатор документа.
            doc (dict): Документ для сохранения.

        Returns:
            ObjectApiResponse: Результат индексации.

        Raises:
            BadRequestError, RequestError: Некорректный 
            документ или запрос.
            NotFoundError: Индекс не найден.
            ApiError: Другие ошибки Elasticsearch.
            ConnectionError, ConnectionTimeout: Ошибки сети.
            ValueError, TypeError: Ошибки некорректных аргументов.

        """
        return await self._client.index(
            index=index,
            id=id,
            document=doc,
        )

    @deal.raises(
        NotFoundError,
        ApiError,
        ConnectionError,
        ConnectionTimeout,
        ValueError,
        TypeError,
    )
    async def delete(
        self,
        index: str,
        id: str,
    ) -> ObjectApiResponse:
        """
        Удаление документа по идентификатору.

        Args:
            index (str): Название индекса.
            id (str): Идентификатор документа для удаления.

        Returns:
            ObjectApiResponse: Результат удаления.

        Raises:
            NotFoundError: Если документ или индекс не найден.
            ApiError: Другие ошибки Elasticsearch.
            ConnectionError, ConnectionTimeout: Ошибки сети.
            ValueError, TypeError: Ошибки некорректных аргументов.

        """
        return await self._client.delete(index=index, id=id)

    @deal.raises(
        NotFoundError,
        ConflictError,
        RequestError,
        ApiError,
        ConnectionError,
        ConnectionTimeout,
        ValueError,
        TypeError,
    )
    async def update(
        self,
        index: str,
        id: str,
        fields: dict,
    ) -> ObjectApiResponse:
        """
        Частичное обновление документа.

        Args:
            index (str): Название индекса.
            id (str): Идентификатор документа.
            fields (dict): Поля для обновления.

        Returns:
            ObjectApiResponse: Результат обновления.

        Raises:
            NotFoundError: Если документ не найден.
            ConflictError: Если возник конфликт 
            версий (version conflict).
            RequestError: Некорректный запрос или payload.
            ApiError: Другие ошибки Elasticsearch.
            ConnectionError, ConnectionTimeout: Ошибки сети.
            ValueError, TypeError: Ошибки некорректных аргументов.

        """
        return await self._client.update(
            index=index,
            id=id,
            doc=fields,
        )
