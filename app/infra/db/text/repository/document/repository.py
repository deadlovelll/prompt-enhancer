from typing import Union

from dacite import from_dict
from elastic_transport import ObjectApiResponse

from domain.text_document.model import TextDocument
from infra.db.text.client import TextDbClient
from infra.db.text.repository.document.query import (
    SearchQueryBuilder,
    ElasticQuery,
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
    ) -> list[TextDocument]:
        
        # Формируем поисковой запрос в базу данных
        query: ElasticQuery = self._search_query_builder.build(tokens)
        # Отправляем запрос в базу данных и получаем ответ
        results: ObjectApiResponse = await self._client.search(
            "document", 
            query,
        )
        # Создаем список для аутпута
        output: list[TextDocument] = []
        # Собираем все совпадения
        for result in results["hits"]["hits"]:
            # Создаем словарь с нужными данными
            raw_data: dict[str, Union[str, int, float]]
            raw_data = {
                "id": result["_id"],
                "content": result["_source"]["content"],
                "relevance_score": result["_score"]
            }
            # Маппим словарь в доменную модель
            domain_document = from_dict(TextDocument, raw_data)
            # Добавляем ее в список
            output.append(domain_document)
        
        # Возвращаем релевантные документы
        return output