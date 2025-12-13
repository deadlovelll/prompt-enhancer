import unittest

from domain.document.model import DocumentChunk
from domain.document.services import CombuRanker


class TestCombuRanker(unittest.TestCase):

    def setUp(self):
        self.docs: list[DocumentChunk] = [
            DocumentChunk(
                id=1,
                document_id=101,
                content="Документ о нейронных сетях",
                text_score=0.8,
                vector_score=0.5,
            ),
            DocumentChunk(
                id=2,
                document_id=102,
                content="Документ о машинном обучении",
                text_score=0.9,
                vector_score=0.4,
            ),
            DocumentChunk(
                id=3,
                document_id=103,
                content="Документ про футбол",
                text_score=0.1,
                vector_score=0.9,
            ),
        ]
        self.bm25_norm: list[float] = [0.8, 0.9, 0.1]
        self.vec_norm: list[float] = [0.5, 0.4, 0.9]

        self.rank: CombuRanker = CombuRanker()

    def test_total_score_calculation(self):
        weight_bm25: float = 0.5
        weight_vec: float = 0.3
        weight_rerank: float = 0.2

        self.rank.rank(
            self.docs,
            self.bm25_norm,
            self.vec_norm,
            weight_bm25,
            weight_vec,
            weight_rerank,
        )
        expected_scores: list[float] = [
            0.5*0.8 + 0.3*0.5 + 0.2*0.5,
            0.5*0.9 + 0.3*0.4 + 0.2*0.4,
            0.5*0.1 + 0.3*0.9 + 0.2*0.9,
        ]

        for doc, expected in zip(self.docs, expected_scores):
            self.assertEqual(doc.total_score, expected)

    def test_ranks_bm25(self):
        ranks_bm25: dict[int, int]
        ranks_bm25, _ = self.rank.rank(
            self.docs,
            self.bm25_norm,
            self.vec_norm,
            0.5, 0.3, 0.2,
        )
        self.assertEqual(ranks_bm25[102], 1)
        self.assertEqual(ranks_bm25[101], 2)
        self.assertEqual(ranks_bm25[103], 3)

    def test_ranks_vec(self):
        ranks_vec: dict[int, int]
        _, ranks_vec = self.rank.rank(
            self.docs,
            self.bm25_norm,
            self.vec_norm,
            0.5, 0.3, 0.2,
        )
        self.assertEqual(ranks_vec[103], 1)
        self.assertEqual(ranks_vec[101], 2)
        self.assertEqual(ranks_vec[102], 3)
