import math
import unittest

from domain.document_chunks.model import DocumentChunk
from domain.document_chunks.services import VectorDistanceSimilarity


class TestVectorDistanceSimilarity(unittest.TestCase):

    def setUp(self):
        self.converter: VectorDistanceSimilarity = VectorDistanceSimilarity()

    def test_retrieve_computes_similarity(self) -> None:
        chunks: list[DocumentChunk] = [
            DocumentChunk(id=1, document_id=1, text="a", vec_distance=1.0),
            DocumentChunk(id=2, document_id=1, text="b", vec_distance=3.0),
            DocumentChunk(id=3, document_id=1, text="c", vec_distance=None),
        ]

        self.converter.retrieve(chunks)
        self.assertAlmostEqual(chunks[0].vec_similarity, math.exp(-1.0))
        self.assertAlmostEqual(chunks[1].vec_similarity, math.exp(-3.0))
        self.assertIsNone(chunks[2].vec_similarity)

    def test_retrieve_empty_list(self) -> None:
        chunks: list[DocumentChunk] = []
        self.converter.retrieve(chunks)
        self.assertEqual(chunks, [])

    def test_retrieve_with_all_none_distances(self) -> None:
        chunks: list[DocumentChunk] = [
            DocumentChunk(id=4, document_id=1, text="d", vec_distance=None),
            DocumentChunk(id=5, document_id=1, text="e", vec_distance=None),
        ]
        self.converter.retrieve(chunks)
        for c in chunks:
            self.assertIsNone(c.vec_similarity)
