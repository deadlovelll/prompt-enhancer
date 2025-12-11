from psycopg.rows import DictRow

from domain.document.model.model import Document
from infra.db.vector.client import VectorDbClient
from infra.utils.object_mapper import ObjectMapper


class VectorDocumentRepository:

    __slots__ = ('_client', '_object_mapper')

    def __init__(
        self,
        client: VectorDbClient,
        object_mapper: ObjectMapper,
    ) -> None:

        self._client: VectorDbClient = client
        self._object_mapper: ObjectMapper = object_mapper

    async def get(
        self,
        vectors: list[list[float]],
    ) -> list[Document]:

        query: str = f"""
            SELECT 
                id, 
                document_id, 
                embedding <-> %s AS distance, 
                content
            FROM documents
            ORDER BY embedding <-> %s
            LIMIT 5
        """
        rows: list[DictRow] = await self._client.search(
            query, 
            vectors,
            vectors,
        )
        domain_documents: list[Document] = []
        for row in rows:
            domain_document: Document = self._object_mapper.map_from_raw(
                dict(row), 
                Document,
            )
            domain_documents.append(domain_document)
        return domain_documents
