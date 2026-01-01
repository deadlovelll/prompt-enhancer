import unittest

from domain.document_chunks.model import DocumentChunk
from domain.shared.services import ResultSorter


class TestResultSorter(unittest.TestCase):

    def setUp(self):
        self.sorter: ResultSorter = ResultSorter()
        self.chunks: list[DocumentChunk] = [
            DocumentChunk(id=1, document_id=1, text="Doc1", final_score=3.0),
            DocumentChunk(id=2, document_id=1, text="Doc2", final_score=5.0),
            DocumentChunk(id=3, document_id=1, text="Doc3", final_score=1.0),
        ]

    def test_sort_descending_final_score(self):
        sorted_chunks: list[DocumentChunk] = self.sorter.sort(self.chunks)
        scores: list[float] = [c.final_score for c in sorted_chunks]
        self.assertEqual(scores, [5.0, 3.0, 1.0])

    def test_sort_empty_list(self):
        sorted_chunks: list[DocumentChunk] = self.sorter.sort([])
        self.assertEqual(sorted_chunks, [])

    def test_sort_equal_scores(self):
        chunks: list[DocumentChunk] = [
            DocumentChunk(id=1, document_id=1, text="Doc1", final_score=2.0),
            DocumentChunk(id=2, document_id=1, text="Doc2", final_score=2.0),
        ]
        sorted_chunks: list[DocumentChunk] = self.sorter.sort(chunks)
        self.assertCountEqual([c.id for c in sorted_chunks], [1, 2])
