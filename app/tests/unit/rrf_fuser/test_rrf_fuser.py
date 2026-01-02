from uuid import uuid4
import unittest

from domain.document_chunks.model import DocumentChunk
from domain.document_chunks.services import RRFFuser


class TestRRFFuser(unittest.TestCase):

    def setUp(self):
        self.fuser: RRFFuser = RRFFuser()
        self.chunk_id_1: str = str(uuid4())
        self.chunk_id_2: str = str(uuid4())

    def test_fuse_with_both_ranks(self):
        chunks: list[DocumentChunk] = [
            DocumentChunk(
                id=self.chunk_id_1, 
                document_id=1, 
                text="doc1", 
                bm25_rank=1, 
                vec_rank=2,
            ),
            DocumentChunk(
                id=self.chunk_id_2, 
                document_id=1, 
                text="doc2", 
                bm25_rank=3, 
                vec_rank=4,
            ),
        ]
        self.fuser.fuse(chunks)
        for c in chunks:
            self.assertGreater(c.fused_score, 0)
            self.assertLess(c.fused_score, 1)

        self.assertGreater(chunks[0].fused_score, chunks[1].fused_score)

    def test_fuse_with_only_bm25(self):
        chunks: list[DocumentChunk] = [
            DocumentChunk(
                id=self.chunk_id_1, 
                document_id=1, 
                text="doc3", 
                bm25_rank=5,
            )
        ]
        self.fuser.fuse(chunks)

        self.assertAlmostEqual(chunks[0].fused_score, 0.5)

    def test_fuse_with_only_vec(self):
        chunks: list[DocumentChunk] = [
            DocumentChunk(
                id=self.chunk_id_1, 
                document_id=1, 
                text="doc4", 
                vec_rank=10,
            )
        ]
        self.fuser.fuse(chunks)
        self.assertAlmostEqual(chunks[0].fused_score, 0.5)

    def test_fuse_with_no_ranks(self):
        chunks: list[DocumentChunk] = [
            DocumentChunk(
                id=self.chunk_id_1, 
                document_id=1, 
                text="doc5",
            )
        ]
        self.fuser.fuse(chunks)
        self.assertEqual(chunks[0].fused_score, 0.5)

    def test_fuse_with_multiple_same_score(self):
        chunks: list[DocumentChunk] = [
            DocumentChunk(
                id=self.chunk_id_1, 
                document_id=1, 
                text="doc6", 
                bm25_rank=1,
            ),
            DocumentChunk(
                id=self.chunk_id_2, 
                document_id=1, 
                text="doc7", 
                bm25_rank=1,
            ),
        ]
        self.fuser.fuse(chunks)
        self.assertAlmostEqual(chunks[0].fused_score, chunks[1].fused_score)
