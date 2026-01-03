
from dacite import from_dict
import deal
from elastic_transport import ObjectApiResponse

from config.settings import settings
from domain.user.model import User
from domain.document_chunks.model.model import DocumentChunk
from domain.shared.exceptions import DatabaseException, UnexpectedException
from infra.db.text.client import TextDbClient
from infra.db.text.exceptions import TEXT_DATABASE_EXCEPTIONS
from infra.db.text.query import (
    ActionCreator,
    ElasticQuery,
    SearchQueryBuilder,
    TextDeleteQuery,
)
from infra.logger import Logger


class TextDocumentRepository:
    """
    Репозиторий для получения документов из полнотекстовой базы данных.

    Инкапсулирует работу с текстовым поиском (например, Elasticsearch):
    - формирование поискового запроса,
    - выполнение запроса к БД,
    - преобразование сырых данных в доменные объекты DocumentChunk.

    Любые ошибки инфраструктурного уровня преобразуются
    в доменное исключение DatabaseException.
    """

    # Слоты для экономии памяти
    __slots__ = (
        "_action_creator",
        "_client",
        "_logger",
        "_search_query_builder",
        "_delete_query"
    )

    def __init__(
        self,
        client: TextDbClient,
        search_query_builder: SearchQueryBuilder,
        action_creator: ActionCreator,
        delete_query: TextDeleteQuery,
        logger: Logger,
    ) -> None:
        """
        Инициализация репозитория полнотекстового поиска.

        Args:
            client (TextDbClient): Клиент для взаимодействия
            с полнотекстовой базой данных.
            search_query_builder (SearchQueryBuilder): Билдер,
            формирующий поисковый запрос по токенам.

        """
        # Клиент полнотекстовой базы данных
        self._client: TextDbClient = client
        # Билдер поискового запроса для базы данных
        self._search_query_builder: SearchQueryBuilder = search_query_builder
        # Создатель данных для записи
        self._action_creator: ActionCreator = action_creator
        # Билдер запроса для удаления чанков
        self._delete_query: TextDeleteQuery = delete_query
        # Логгер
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
        access_level: int,
        index: str = settings.ELASTISEARCH_INDEX,
    ) -> None:
        """
        Создаёт семантические чанки документа и сохраняет их в базу 
        данных.

        На основе переданных чанков:
        - формируются действия для вставки через `_action_creator`,
        - выполняется bulk-вставка в базу данных через `_client`.

        Args:
            document_id (int): Идентификатор документа, к которому 
            относятся чанки.
            semantic_chunks (list[tuple[str, str]]): Список 
            семантических чанков в формате `(chunk_id, chunk_text)`.

        Returns:
            None

        Raises:
            DatabaseException: В случае ошибки при записи в базу данных.
            UnexpectedException: В случае неожиданной ошибки при 
            обработке данных.

        """
        try:
            # Обьявляем тип actions
            actions: list[dict[str, str | dict[str, int | str]]]
            # Получаем действия для базы данных
            actions = self._action_creator.create(
                user,
                document_id,
                semantic_chunks,
                index,
                access_level,
            )
            # Вставляем данные батчем
            await self._client.bulk_index(actions)

        # В случае ошибки связанной с базой данных
        # - ререйзим в доменную ошибку
        except TEXT_DATABASE_EXCEPTIONS as e:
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
        text: str,
        index: str = settings.ELASTISEARCH_INDEX,
    ) -> list[DocumentChunk]:
        """
        Выполняет полнотекстовый поиск документов по переданным токенам.

        На основе списка токенов:
        - формируется поисковый запрос,
        - выполняется запрос к базе данных,
        - результаты преобразуются в список DocumentChunk
          с заполненными BM25-скорами и рангами.

        Args:
            tokens (list[str]): Список токенов поискового запроса.

        Returns:
            list[DocumentChunk]: Список релевантных чанков документов,
            отсортированных в порядке релевантности (по рангу поиска).

        Raises:
            DatabaseException: В случае любой ошибки при работе
            с полнотекстовой базой данных или преобразовании данных.

        """
        try:
            # Формируем поисковой запрос в базу данных
            query: ElasticQuery = self._search_query_builder.build(
                user, 
                text,
            )
            # Отправляем запрос в базу данных и получаем ответ
            results: ObjectApiResponse = await self._client.search(
                index,
                query,
            )
            # Создаем список для аутпута
            output: list[DocumentChunk] = []
            # Собираем все совпадения
            for rank, hit in enumerate(results["hits"]["hits"], start=1):
                # Создаем словарь с нужными данными
                raw_data: dict[str, str | int | float]
                raw_data = {
                    "id": hit["_id"],
                    "document_id": hit["_source"]["document_id"],
                    "text": hit["_source"]["text"],
                    "bm25_score": hit["_score"],
                    "bm25_rank": rank,
                }
                # Маппим словарь в доменную модель
                domain_document = from_dict(DocumentChunk, raw_data)
                # Добавляем ее в список
                output.append(domain_document)

            # Возвращаем релевантные документы
            return output

        # В случае ошибки связанной с базой данных
        # - ререйзим в доменную ошибку
        except TEXT_DATABASE_EXCEPTIONS as e:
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
    async def delete(
        self,
        user: User, 
        document_id: int,
        index: str = settings.ELASTISEARCH_INDEX,
    ) -> bool:
        """
        Удаляет все документы (чанки), связанные с документом,
        по значению поля `document_id`.

        Args:
            user (User): Текущий пользователь, производящий операцию.
            document_id (int): Идентификатор документа,
            по которому удаляются связанные записи.
            index (str, optional): Название индекса Elasticsearch.
            Defaults to "document".

        Raises:
            DatabaseException: Ошибки Elasticsearch или сети.
            UnexpectedException: Любые непредвиденные ошибки.

        """
        try:
            # Получаем текст запроса на удаление чанков
            query: dict[str, dict[str, int]] = self._delete_query.get(
                user, 
                document_id,
            )
            # Удаляем все чанки из базы данных,
            # связанные с документом
            response = await self._client.delete(index, query)
            return response["deleted"] > 0
            
        # В случае ошибки связанной с базой данных
        # - ререйзим в доменную ошибку
        except TEXT_DATABASE_EXCEPTIONS as e:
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
