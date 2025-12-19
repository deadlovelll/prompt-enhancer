from typing import Union, Any

import deal
from elastic_transport import ObjectApiResponse
from elasticsearch.helpers import async_bulk
from elasticsearch import AsyncElasticsearch

from config.settings import settings
from infra.db.text.repository.document.query import ElasticQuery
from infra.db.text.exceptions import TEXT_DATABASE_EXCEPTIONS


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
        *TEXT_DATABASE_EXCEPTIONS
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
        *TEXT_DATABASE_EXCEPTIONS
    )
    async def bulk_index(
        self,
        actions: list[dict[str, str | dict[str, int | str]]]
    ) -> tuple[int, Union[int, list[Any]]]:
        """
        Массовая индексация документов в Elasticsearch.

        На основе переданных действий:
        - выполняется bulk-вставка через `async_bulk`,
        - возвращается количество успешно обработанных документов 
        и информация о возможных ошибках.

        Args:
            actions (list[dict[str, str | dict[str, int | str]]]): 
                Список действий для bulk-вставки. Каждый элемент должен 
                содержать ключи `index`, `id` и `document` (или другие 
                необходимые поля для операций bulk).

        Returns:
            tuple[int, Union[int, list[Any]]]: 
                Кортеж, где первый элемент — количество успешно 
                обработанных документов, второй элемент — либо число 
                ошибок, либо список подробностей по ошибкам.

        Raises:
            BadRequestError, RequestError: Некорректный документ или 
            запрос.
            NotFoundError: Если индекс не найден.
            ApiError: Другие ошибки Elasticsearch.
            ConnectionError, ConnectionTimeout: Ошибки сети.
            ValueError, TypeError: Ошибки некорректных аргументов.
        """
        
        return await async_bulk(self._client, actions)

    @deal.raises(
        *TEXT_DATABASE_EXCEPTIONS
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
