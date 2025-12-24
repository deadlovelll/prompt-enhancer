import unittest
import uuid

from application.documents.services.vector_creator import VectorCreator
from infra.utils import NewSentenceEmbedder, Tokenizer
from infra.db.vector.client import VectorDbClient
from infra.db.vector.repository.document import VectorDocumentRepository
from infra.utils import ObjectMapper
from infra.db.vector.query import (
    ListDocumentsQuery, 
    CreateDocumentChunkQuery, 
    TupleCreator
)
from infra.logger import Logger
from tests.util import EMBEDDER_CPP


class TestVectorCreatorIntegration(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.tokenizer: Tokenizer = Tokenizer()
        self.new_embedder: NewSentenceEmbedder = NewSentenceEmbedder(
            tokenizer=self.tokenizer, 
            embedder=EMBEDDER_CPP,
        )

        self.vector_db_client: VectorDbClient = VectorDbClient()
        await self.vector_db_client.startup()

        self.repo: VectorDocumentRepository = VectorDocumentRepository(
            client=self.vector_db_client,
            object_mapper=ObjectMapper(),
            list_query=ListDocumentsQuery(),
            create_query=CreateDocumentChunkQuery(),
            tuple_creator=TupleCreator(),
            logger=Logger(),
        )
        self.vector_creator: VectorCreator = VectorCreator(
            new_embedder=self.new_embedder, 
            repo=self.repo,
        )

        async with self.vector_db_client.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.execute("DELETE FROM documents")

    async def asyncTearDown(self):
        await self.vector_db_client.shutdown()

    async def test_create_vectors(self):
        document_id: int = 123
        semantic_chunks: list[tuple[str, str]] = [
            (str(uuid.uuid4()), "This is a test chunk."),
            (str(uuid.uuid4()), "Another chunk for embedding."),
        ]

        await self.vector_creator.create(document_id, semantic_chunks)

        rows = await self.vector_db_client.search(
            "SELECT id, content FROM documents WHERE document_id=123 ORDER BY id",
        )
        self.assertEqual(len(rows), len(semantic_chunks))
        for row, chunk in zip(rows, semantic_chunks):
            self.assertEqual(row[0], chunk[0])
            self.assertEqual(row[1], chunk[1])