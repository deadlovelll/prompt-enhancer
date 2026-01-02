import json
import unittest
from uuid import uuid4
from random import randint

from fastapi_msgspec.responses import MsgSpecJSONResponse

from infra.db.vector.client import VectorDbClient
from infra.db.text.query import ActionCreator, SearchQueryBuilder
from infra.db.vector.repository.document import VectorDocumentRepository
from infra.db.vector.query import (
    CreateDocumentChunkQuery,
    ListDocumentsQuery,
    DeleteQuery,
    TupleCreator,
)
from infra.db.text.client.client import TextDbClient
from infra.db.text.repository.document import TextDocumentRepository
from infra.utils.object_mapper import ObjectMapper
from infra.logger import Logger

from application.documents.services import ChunkDeleter
from application.documents.use_cases import DeleteDocumentUseCase
from infra.adapters.documents import DeleteDocumentAdapter
from domain.document_chunks.model.model import DocumentChunk


class TestDeleteDocumentAdapterFunctional(unittest.IsolatedAsyncioTestCase):
    
    async def _get_response_content(
        self, 
        response: MsgSpecJSONResponse,
    ) -> str:
        
        return json.loads(response.body.decode("utf-8"))
    
    async def asyncSetUp(self) -> None:
        self.vector_client: VectorDbClient = VectorDbClient()
        await self.vector_client.startup()

        self.text_client: TextDbClient = TextDbClient()
        await self.text_client.startup()
        self.index: str = "document_test"
        if not await self.text_client._client.indices.exists(
            index=self.index,
        ):
            await self.text_client._client.indices.create(index=self.index)

        self.logger: Logger = Logger()
        self.object_mapper: ObjectMapper = ObjectMapper()
        self.tuple_creator: TupleCreator = TupleCreator()
        self.create_query: CreateDocumentChunkQuery = (
            CreateDocumentChunkQuery()
        )
        self.list_query: ListDocumentsQuery = ListDocumentsQuery()
        self.delete_query: DeleteQuery = DeleteQuery()

        self.vector_repo = VectorDocumentRepository(
            client=self.vector_client,
            object_mapper=self.object_mapper,
            list_query=self.list_query,
            create_query=self.create_query,
            delete_query=self.delete_query,
            tuple_creator=self.tuple_creator,
            logger=self.logger,
        )

        self.text_repo: TextDocumentRepository = TextDocumentRepository(
            client=self.text_client,
            search_query_builder=SearchQueryBuilder(),  
            action_creator=ActionCreator(),        
            logger=self.logger,
        )

        self.chunk_deleter: ChunkDeleter = ChunkDeleter(
            text_repo=self.text_repo,
            vector_repo=self.vector_repo,
        )
        self.delete_usecase: DeleteDocumentUseCase = DeleteDocumentUseCase(
            chunk_deleter=self.chunk_deleter
        )
        self.adapter = DeleteDocumentAdapter(use_case=self.delete_usecase)

    async def asyncTearDown(self) -> None:
        await self.vector_client.shutdown()
        await self.text_client._client.indices.delete(index=self.index)
        await self.text_client._client.close()

    async def test_delete_document_removes_from_both_databases_and_returns_response(
        self,
    ) -> None:
        
        chunk_id = str(uuid4())
        doc_id: int = randint(1000, 9999)
        vector_chunks: list[tuple[str, str]] = [(chunk_id, "vector chunk")]
        vectors: list[list[float]] = [[0.1] * 384]  
        await self.vector_repo.create(doc_id, vector_chunks, vectors)

        text_chunks = [("1", "text chunk")]
        await self.text_repo.create(
            document_id=doc_id, 
            semantic_chunks=text_chunks, 
            index=self.index,
        )
        await self.text_client._client.indices.refresh(index=self.index)

        vector_results: list[DocumentChunk] = await self.vector_repo.get(
            [vectors[0]],
        )
        self.assertTrue(any(r.document_id == doc_id for r in vector_results))

        text_results: list[DocumentChunk] = await self.text_repo.get(
            "chunk", 
            self.index,
        )
        self.assertTrue(any(r.document_id == doc_id for r in text_results))

        response: MsgSpecJSONResponse = await self.adapter.delete_document(
            doc_id,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            await self._get_response_content(response), 
            "Документ успешно удален",
        )

        vector_results_after: list[DocumentChunk] = await self.vector_repo.get(
            [vectors[0]],
        )
        self.assertFalse(
            any(r.document_id == doc_id for r in vector_results_after)
        )

        text_results_after: list[DocumentChunk] = await self.text_repo.get(
            "chunk", 
            self.index,
        )
        self.assertFalse(
            any(r.document_id == doc_id for r in text_results_after)
        )