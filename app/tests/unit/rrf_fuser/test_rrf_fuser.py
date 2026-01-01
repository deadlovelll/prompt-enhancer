import unittest

from domain.document_chunks.model import DocumentChunk
from domain.document_chunks.services import RRFFuser


class TestRRFFuser(unittest.TestCase):

    def setUp(self):
        self.fuser: RRFFuser = RRFFuser()

    def test_fuse_with_both_ranks(self):
        chunks: list[DocumentChunk] = [
            DocumentChunk(
                id=1,
                document_id=1,
                text="doc1",
                bm25_rank=1,
                vec_rank=2,
            ),
            DocumentChunk(
                id=2,
                document_id=1,
                text="doc2",
                bm25_rank=3,
                vec_rank=4,
            ),
        ]
        self.fuser.fuse(chunks)
        K: int = 60
        self.assertAlmostEqual(chunks[0].fused_score, 1/(K+1) + 1/(K+2))
        self.assertAlmostEqual(chunks[1].fused_score, 1/(K+3) + 1/(K+4))

    def test_fuse_with_only_bm25(self):
        chunks: list[DocumentChunk] = [
            DocumentChunk(id=3, document_id=1, text="doc3", bm25_rank=5),
        ]
        self.fuser.fuse(chunks)
        K: int = 60
        self.assertAlmostEqual(chunks[0].fused_score, 1/(K+5))

    def test_fuse_with_only_vec(self):
        chunks: list[DocumentChunk] = [
            DocumentChunk(id=4, document_id=1, text="doc4", vec_rank=10),
        ]
        self.fuser.fuse(chunks)
        K: int = 60
        self.assertAlmostEqual(chunks[0].fused_score, 1/(K+10))

    def test_fuse_with_no_ranks(self):
        chunks: list[DocumentChunk] = [
            DocumentChunk(id=5, document_id=1, text="doc5"),
        ]
        self.fuser.fuse(chunks)
        self.assertEqual(chunks[0].fused_score, 0.0)
