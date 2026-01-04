from random import randint
import unittest
from uuid import uuid4

from application.documents.services import ChunkDeleter
from core.constants.user import UserRole
from domain.user.model import User
from domain.document_chunks.model import DocumentChunk
from domain.shared.exceptions import NoSuchDocumentException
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
from infra.db.vector.repository.document import VectorDocumentRepository
from infra.logger import Logger
from infra.utils.object_mapper import ObjectMapper
from infra.db.common.repository.document_history import (
    DocumentHistoryRepository,
)
from infra.db.common.query import (
    ListDocumentHistoryQuery,
    CreateDocumentHistoryQuery,
    DeleteDocumentHistoryQuery,
    DocumentHistoryTupleCreator,
)

class TestChunkDeleterIntegration(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.vector_client: VectorDbClient = VectorDbClient()
        await self.vector_client.startup()
        self.text_client: TextDbClient = TextDbClient()
        await self.text_client.startup()
        self.user_id: str = str(uuid4())
        self.user = User(
            id=self.user_id,
            name="John Doe",
            email="admin@email.com",
            access_level=100,
            role=UserRole.ADMINISTRATOR,
        )

        self.vector_repo: VectorDocumentRepository = VectorDocumentRepository(
            client=self.vector_client,
            object_mapper=ObjectMapper(),
            list_query=ListDocumentsQuery(),
            create_query=CreateDocumentChunkQuery(),
            delete_query=DeleteQuery(),
            tuple_creator=TupleCreator(),
            logger=Logger(),
        )

        self.text_repo: TextDocumentRepository = TextDocumentRepository(
            client=self.text_client,
            search_query_builder=SearchQueryBuilder(),
            action_creator=ActionCreator(),
            delete_query=TextDeleteQuery(),
            logger=Logger(),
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
                object_mapper=ObjectMapper(),
                list_query=self.doc_history_list_query,
                create_query=self.doc_hsitory_create_query,
                delete_query=self.doc_history_delete_query,
                tuple_creator=self.doc_history_tuple_create,
                logger=Logger(),
            )
        )
        self.deleter: ChunkDeleter = ChunkDeleter(
            text_repo=self.text_repo,
            vector_repo=self.vector_repo,
            doc_history_repo=self.doc_history_repo,
        )
        self.test_index: str = "document_test"
        if not await self.text_client._client.indices.exists(
            index=self.test_index,
        ):
            await self.text_client._client.indices.create(
                index=self.test_index,
            )

    async def asyncTearDown(self) -> None:
        async with self.vector_client.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    "DELETE FROM documents;",
                )
                await conn.commit()
        await self.text_client._client.indices.delete(index=self.test_index)
        await self.vector_client.shutdown()
        await self.text_client._client.close()

    async def test_delete_removes_chunks_from_both_repos(self):
        doc_id: int = randint(1000, 9999)

        chunks: list[tuple[str, str]] = [(str(uuid4()), "Тестовый фрагмент")]
        vectors: list[list[float]] = [[0.1] * 384]
        await self.vector_repo.create(self.user, doc_id, chunks, vectors, 100)

        await self.text_client._client.index(
            index=self.test_index,
            id=str(doc_id),
            document={
                "document_id": doc_id, 
                "text": "Тестовый фрагмент",
                "created_by": 1,
                "access_level": 100,
            },
        )
        await self.text_client._client.indices.refresh(index=self.test_index)

        vector_results: list[DocumentChunk] = await self.vector_repo.get(
            self.user,
            [vectors[0]],
        )
        self.assertTrue(any(r.document_id == doc_id for r in vector_results))

        text_results: list[DocumentChunk] = await self.text_repo.get(
            self.user,
            "Тестовый фрагмент",
            self.test_index,
        )
        self.assertTrue(any(r.document_id == doc_id for r in text_results))

        await self.deleter.delete(self.user, doc_id)

        vector_results_after: list[DocumentChunk] = await self.vector_repo.get(
            self.user,
            [vectors[0]],
        )
        self.assertFalse(
            any(r.document_id == doc_id for r in vector_results_after),
        )

        text_results_after: list[DocumentChunk] = await self.text_repo.get(
            self.user,
            "Тестовый",
            self.test_index,
        )
        self.assertFalse(
            any(r.document_id == doc_id for r in text_results_after),
        )

    async def test_delete_document_by_other_user_raises(self):
        doc_id: int = randint(1000, 9999)

        owner_user = self.user
        chunks: list[tuple[str, str]] = [(str(uuid4()), "Чужой фрагмент")]
        vectors: list[list[float]] = [[0.1] * 384]
        await self.vector_repo.create(owner_user, doc_id, chunks, vectors, 100)

        await self.text_client._client.index(
            index=self.test_index,
            id=str(doc_id),
            document={
                "document_id": doc_id,
                "text": "Чужой фрагмент",
                "created_by": owner_user.id,
                "access_level": 100,
            },
        )
        await self.text_client._client.indices.refresh(index=self.test_index)

        other_user_id = str(uuid4())
        other_user = User(
            id=other_user_id,
            name="Jane Doe",
            email="user2@email.com",
            access_level=100,
            role=UserRole.MANAGER,
        )

        with self.assertRaises(NoSuchDocumentException):
            await self.deleter.delete(other_user, doc_id)

        vector_results: list[DocumentChunk] = await self.vector_repo.get(
            owner_user,
            [vectors[0]],
        )
        self.assertTrue(any(r.document_id == doc_id for r in vector_results))

        text_results: list[DocumentChunk] = await self.text_repo.get(
            owner_user,
            "Чужой фрагмент",
            self.test_index,
        )
        self.assertTrue(any(r.document_id == doc_id for r in text_results))