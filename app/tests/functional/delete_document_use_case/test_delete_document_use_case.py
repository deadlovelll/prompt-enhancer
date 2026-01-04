from random import randint
import unittest
from uuid import uuid4

from application.documents.services import ChunkDeleter
from application.documents.use_cases import DeleteDocumentUseCase
from core.constants.user import UserRole
from domain.user.model import User
from domain.document_chunks.model.model import DocumentChunk
from infra.db.text.client.client import TextDbClient
from infra.db.text.query import (
    ActionCreator, 
    SearchQueryBuilder,
    TextDeleteQuery,
)
from infra.db.text.repository.document import TextDocumentRepository
from infra.db.vector.client import VectorDbClient
from infra.db.vector.query import (
    CreateDocumentChunkQuery,
    DeleteQuery,
    ListDocumentsQuery,
    TupleCreator,
)
from infra.db.common.repository.document_history import (
    DocumentHistoryRepository,
)
from infra.db.common.query import (
    ListDocumentHistoryQuery,
    CreateDocumentHistoryQuery,
    DeleteDocumentHistoryQuery,
    DocumentHistoryTupleCreator,
)
from infra.db.vector.repository.document import VectorDocumentRepository
from infra.logger import Logger
from infra.utils.object_mapper import ObjectMapper


class TestDeleteDocumentUseCaseIntegration(unittest.IsolatedAsyncioTestCase):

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

        self.vector_repo: VectorDocumentRepository = VectorDocumentRepository(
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
            delete_query=TextDeleteQuery(),
            logger=self.logger,
        )
        self.doc_history_tuple_create: DocumentHistoryTupleCreator = (
            DocumentHistoryTupleCreator()
        )
        self.doc_history_delete_query: DeleteDocumentHistoryQuery = (
            DeleteDocumentHistoryQuery()
        )
        self.doc_history_list_query: ListDocumentHistoryQuery = (
            ListDocumentHistoryQuery()
        )
        self.doc_hsitory_create_query: CreateDocumentHistoryQuery = (
            CreateDocumentHistoryQuery()
        )
        self.doc_history_repo: DocumentHistoryRepository = (
            DocumentHistoryRepository(
                client=self.vector_client,
                object_mapper=self.object_mapper,
                list_query=self.doc_history_list_query,
                create_query=self.doc_hsitory_create_query,
                delete_query=self.doc_history_delete_query,
                tuple_creator=self.doc_history_tuple_create,
                logger=self.logger,
            )
        )
        self.user: User = User(
            id=1,
            name="John Doe",
            email="admin@email.com",
            access_level=100,
            role=UserRole.ADMINISTRATOR,
        )
        self.chunk_deleter: ChunkDeleter = ChunkDeleter(
            text_repo=self.text_repo,
            vector_repo=self.vector_repo,
            doc_history_repo=self.doc_history_repo,
        )
        self.delete_usecase: DeleteDocumentUseCase = DeleteDocumentUseCase(
            chunk_deleter=self.chunk_deleter,
        )

    async def asyncTearDown(self) -> None:
        await self.vector_client.shutdown()
        await self.text_client._client.indices.delete(
            index=self.index,
            ignore_unavailable=True,
        )
        await self.text_client._client.close()

    async def test_delete_document_removes_from_both_databases(self):
        doc_id: int = randint(1000, 9999)
        chunk_id: str = str(uuid4())
        vector_chunks: list[tuple[str, str]] = [
            (chunk_id, "vector chunk"),
        ]
        vectors: list[list[float]] = [[0.1] * 384]
        await self.vector_repo.create(
            self.user, 
            doc_id, 
            vector_chunks, 
            vectors,
            100,
        )

        text_chunks: list[tuple[str, str]] = [(chunk_id, "text chunk")]
        await self.text_repo.create(
            user=self.user,
            document_id=doc_id,
            semantic_chunks=text_chunks,
            index=self.index,
            access_level=100,
        )
        await self.text_client._client.indices.refresh(index=self.index)

        vector_results: list[DocumentChunk] = await self.vector_repo.get(
            self.user,
            [vectors[0]],
        )
        self.assertTrue(any(r.document_id == doc_id for r in vector_results))

        text_results: list[DocumentChunk] = await self.text_repo.get(
            self.user,
            "chunk",
            self.index,
        )
        self.assertTrue(any(r.document_id == doc_id for r in text_results))

        await self.delete_usecase.execute(self.user, doc_id)

        vector_results_after: list[DocumentChunk] = await self.vector_repo.get(
            self.user,
            [vectors[0]],
        )
        self.assertFalse(
            any(r.document_id == doc_id for r in vector_results_after),
        )

        text_results_after: list[DocumentChunk] = await self.text_repo.get(
            self.user,
            "chunk",
            self.index,
        )
        self.assertFalse(
            any(r.document_id == doc_id for r in text_results_after),
        )
