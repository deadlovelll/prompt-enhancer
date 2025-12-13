
from dacite import from_dict
from elastic_transport import ObjectApiResponse

from domain.document.model.model import DocumentChunk
from infra.db.text.client import TextDbClient
from infra.db.text.repository.document.query import (
    ElasticQuery,
    SearchQueryBuilder,
)


class TextDocumentRepository:

    # Слоты для экономии памяти
    __slots__ = ('_client', '_search_query_builder')

    def __init__(
        self,
        client: TextDbClient,
        search_query_builder: SearchQueryBuilder,
    ) -> None:

        # Клиент полнотекстовой базы данных
        self._client: TextDbClient = client
        # Билдер поискового запроса для базы данных
        self._search_query_builder: SearchQueryBuilder = search_query_builder

    async def get(
        self,
        tokens: list[str],
    ) -> list[DocumentChunk]:

        # Формируем поисковой запрос в базу данных
        query: ElasticQuery = self._search_query_builder.build(tokens)
        # Отправляем запрос в базу данных и получаем ответ
        results: ObjectApiResponse = await self._client.search(
            "document",
            query,
        )
        # Создаем список для аутпута
        output: list[DocumentChunk] = []
        # Собираем все совпадения
        for result in results["hits"]["hits"]:
            # Создаем словарь с нужными данными
            raw_data: dict[str, str | int | float]
            raw_data = {
                "id": result["_id"],
                "document_id": result["_source"]["document_id"],
                "content": result["_source"]["text"],
                "score": result["_score"],
            }
            # Маппим словарь в доменную модель
            domain_document = from_dict(DocumentChunk, raw_data)
            # Добавляем ее в список
            output.append(domain_document)

        # Возвращаем релевантные документы
        return output
