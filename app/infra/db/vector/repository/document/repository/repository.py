from psycopg.rows import DictRow

from domain.document.model.model import DocumentChunk
from infra.db.vector.client import VectorDbClient
from infra.utils.object_mapper import ObjectMapper
from infra.db.vector.repository.document.query import ListDocumentsQuery


class VectorDocumentRepository:

    __slots__ = ('_client', '_object_mapper', '_list_query')

    def __init__(
        self,
        client: VectorDbClient,
        object_mapper: ObjectMapper,
        list_query: ListDocumentsQuery,
    ) -> None:

        self._client: VectorDbClient = client
        self._object_mapper: ObjectMapper = object_mapper
        self._list_query: ListDocumentsQuery = list_query

    async def get(
        self,
        vectors: list[list[float]],
    ) -> list[DocumentChunk]:
        
        columns = ["id", "document_id", "content", "distance"]

        query: str = self._list_query.get(vectors)
        rows: list[DictRow] = await self._client.search(query)
        domain_documents: list[DocumentChunk] = []
        for row in rows:
            row_dict = dict(zip(columns, row))
            domain_document: DocumentChunk = self._object_mapper.map_from_raw(
                row_dict, 
                DocumentChunk,
            )
            domain_documents.append(domain_document)
        return domain_documents