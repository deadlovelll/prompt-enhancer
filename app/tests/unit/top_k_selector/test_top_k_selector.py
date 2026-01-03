import unittest

from domain.document_chunks.model import DocumentChunk
from domain.shared.services import TopKSelector


class TestTopKSelector(unittest.TestCase):

    def setUp(self) -> None:
        self.selector: TopKSelector = TopKSelector()
        self.chunks: list[DocumentChunk] = [
            DocumentChunk(id=1, document_id=1, text="Doc1", fused_score=0.5),
            DocumentChunk(id=2, document_id=1, text="Doc2", fused_score=0.8),
            DocumentChunk(id=3, document_id=1, text="Doc3", fused_score=0.3),
        ]

    def test_select_top_k(self) -> None:
        top2: list[DocumentChunk] = self.selector.select(self.chunks, k=2)
        scores: list[float] = [c.fused_score for c in top2]
        self.assertEqual(scores, [0.8, 0.5])

    def test_select_k_larger_than_list(self) -> None:
        top5: list[DocumentChunk] = self.selector.select(self.chunks, k=5)
        self.assertEqual(len(top5), 3)

    def test_select_empty_list(self) -> None:
        top: list[DocumentChunk] = self.selector.select([], k=2)
        self.assertEqual(top, [])
