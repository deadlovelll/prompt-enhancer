import unittest

from domain.document.model import DocumentChunk
from domain.document.services import RRFRanker


class TestRRFRanker(unittest.TestCase):

    def setUp(self):
        self.docs: list[DocumentChunk] = [
            DocumentChunk(
                id=1,
                document_id=101,
                content="Документ о нейронных сетях",
                total_score=1.0,
            ),
            DocumentChunk(
                id=2,
                document_id=102,
                content="Документ о машинном обучении",
                total_score=2.0,
            ),
            DocumentChunk(
                id=3,
                document_id=103,
                content="Документ про футбол",
                total_score=0.5,
            ),
        ]

        self.ranks_bm25: dict[int, int] = {
            101: 1,
            102: 2,
        }
        self.ranks_vec: dict[int, int] = {
            101: 3,
            102: 2,
            103: 1,
        }

        self.rrf: RRFRanker = RRFRanker()

    def test_rrf_score_increment(self):
        original_scores: list[float] = [d.total_score for d in self.docs]

        self.rrf.rerank(self.docs, self.ranks_bm25, self.ranks_vec)
        for orig, doc in zip(original_scores, self.docs):
            self.assertGreater(doc.total_score, orig)

    def test_rrf_calculation(self):
        K: int = 60
        expected_101: float = 1.0 + 0.1 * (1/(K + 1) + 1/(K + 3))
        self.rrf.rerank(self.docs, self.ranks_bm25, self.ranks_vec)
        doc_101: DocumentChunk = next(d for d in self.docs if d.document_id == 101)
        self.assertAlmostEqual(doc_101.total_score, expected_101)

    def test_missing_rank(self):
        K: int = 60
        expected_103: float = 0.5 + 0.1 * (1/(K + K) + 1/(K + 1))
        self.rrf.rerank(self.docs, self.ranks_bm25, self.ranks_vec)
        doc_103: DocumentChunk = next(d for d in self.docs if d.document_id == 103)
        self.assertAlmostEqual(doc_103.total_score, expected_103)
