from random import randint
import unittest
from uuid import uuid4

from application.documents.services.chunk_writer import ChunkWriter
from application.documents.services.text_creator import TextCreator
from application.documents.services.vector_creator import VectorCreator
from domain.document_chunks.model.model import DocumentChunk
from domain.user.model import User
from core.constants.user import UserRole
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
from infra.utils import NewSentenceEmbedder, ObjectMapper, Tokenizer
from infra.db.common.repository.document_history import (
    DocumentHistoryRepository,
)
from infra.db.common.query import (
    ListDocumentHistoryQuery,
    CreateDocumentHistoryQuery,
    DeleteDocumentHistoryQuery,
    DocumentHistoryTupleCreator,
)
from tests.util import EMBEDDER_CPP


class TestChunkWriterIntegration(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self) -> None:
        self.vector_client: VectorDbClient = VectorDbClient()
        await self.vector_client.startup()

        self.text_client: TextDbClient = TextDbClient()
        await self.text_client.startup()
        self.text_index: str = "document_test"

        if not await self.text_client._client.indices.exists(
            index=self.text_index,
        ):
            await self.text_client._client.indices.create(index=self.text_index)

        self.logger: Logger = Logger()
        self.object_mapper: ObjectMapper = ObjectMapper()

        self.vector_repo: VectorDocumentRepository = VectorDocumentRepository(
            client=self.vector_client,
            object_mapper=self.object_mapper,
            list_query=ListDocumentsQuery(),
            create_query=CreateDocumentChunkQuery(),
            delete_query=DeleteQuery(),
            tuple_creator=TupleCreator(),
            logger=self.logger,
        )
        self.user = User(
            id=1,
            name="John Doe",
            email="admin@email.com",
            access_level=100,
            role=UserRole.ADMINISTRATOR,
        )

        self.text_repo: TextDocumentRepository = TextDocumentRepository(
            client=self.text_client,
            search_query_builder=SearchQueryBuilder(),
            action_creator=ActionCreator(),
            delete_query=TextDeleteQuery(),
            logger=self.logger,
        )

        self.sent_emb: NewSentenceEmbedder = NewSentenceEmbedder(
            tokenizer=Tokenizer(),
            embedder=EMBEDDER_CPP,
        )

        self.vector_creator: VectorCreator = VectorCreator(
            repo=self.vector_repo,
            new_embedder=NewSentenceEmbedder(
                tokenizer=Tokenizer(),
                embedder=EMBEDDER_CPP,
            ),
        )
        self.text_creator: TextCreator = TextCreator(
            repo=self.text_repo,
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
        self.chunk_writer: ChunkWriter = ChunkWriter(
            vector_creator=self.vector_creator,
            text_creator=self.text_creator,
            doc_history_repo=self.doc_history_repo,
        )

    async def asyncTearDown(self) -> None:
        async with self.vector_client.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    "DELETE FROM documents;",
                )
                await conn.commit()
        await self.text_client._client.indices.delete(index=self.text_index)
        await self.vector_client.shutdown()
        await self.text_client._client.close()

    async def test_write_and_search_by_embedding(self):
        document_id: int = randint(1000, 9999)
        chunks: list[tuple[str, str]] = [
            (str(uuid4()), f"chunk text {i}")
            for i in range(3)
        ]

        await self.chunk_writer.write(
            self.user, 
            document_id, 
            "doc_name",
            chunks, 
            100,
        )
        str_list = [chunk[1] for chunk in chunks]
        query_embedding: list[list[float]] = self.sent_emb.embed(
            str_list,
            to_list=True,
        )
        results: list[DocumentChunk] = await self.vector_repo.get(
            self.user,
            query_embedding,
        )

        self.assertTrue(any(r.document_id == document_id for r in results))
        self.assertGreaterEqual(len(results), 1)

        await self.text_client._client.indices.refresh(index=self.text_index)

        texts: list[DocumentChunk] = await self.text_repo.get(
            self.user,
            chunks[0][1],
            self.text_index,
        )
        self.assertTrue(any(t.document_id == document_id for t in texts))
