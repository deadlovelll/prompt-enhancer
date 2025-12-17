from psycopg.rows import DictRow

from domain.document_chunk.model.model import DocumentChunk
from domain.shared.exceptions import DatabaseException
from infra.db.vector.client import VectorDbClient
from infra.db.vector.repository.document.query import (
    ListDocumentsQuery,
    CreateDocumentChunkQuery,
)
from infra.utils.object_mapper import ObjectMapper


class VectorDocumentRepository:

    __slots__ = ('_client', '_list_query', '_object_mapper', '_create_query')

    def __init__(
        self,
        client: VectorDbClient,
        object_mapper: ObjectMapper,
        list_query: ListDocumentsQuery,
        create_query: CreateDocumentChunkQuery,
    ) -> None:

        self._client: VectorDbClient = client
        self._object_mapper: ObjectMapper = object_mapper
        self._list_query: ListDocumentsQuery = list_query
        self._create_query: CreateDocumentChunkQuery = create_query
        
    async def create(
        self,
        document_id: int,
        chunk_id: str,
        chunk_text: str,
        vectors: list[list[float]],
    ) -> None:
        
        try:
            # Получаем запрос для записи чанка в базу
            query: str = self._create_query.get()
            # Выполянем запрос 
            await self._client.create(
                query, 
                document_id, 
                chunk_id, 
                chunk_text, 
                vectors,
            )
        
        except Exception as e:
            raise DatabaseException()

    async def get(
        self,
        vectors: list[list[float]],
    ) -> list[DocumentChunk]:

        try:
            # Получаем запрос для получение релевантных чанков
            query: str = self._list_query.get(vectors)
            # Получаем результаты из базы
            rows: list[DictRow] = await self._client.search(query)
            # Создаем список доменных обьектов
            domain_documents: list[DocumentChunk] = []
            # Проходимся по всем строкам
            for rank, row in enumerate(rows, start=1):
                doc_id, document_id, content, distance = row
                # Собираем сырые данные из результаты
                raw_dict = {
                    "id": doc_id,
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
        
        except Exception as e:
            raise DatabaseException()
