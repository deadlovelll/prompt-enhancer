import unittest

from domain.document_chunks.model import DocumentChunk
from domain.document_chunks.services import VectorDistanceSimilarity


class TestVectorDistanceSimilarity(unittest.TestCase):

    def setUp(self):
        self.converter: VectorDistanceSimilarity = VectorDistanceSimilarity()

    def test_retrieve_computes_similarity(self):
        chunks: list[DocumentChunk] = [
            DocumentChunk(id=1, document_id=1, text="a", vec_distance=1.0),
            DocumentChunk(id=2, document_id=1, text="b", vec_distance=3.0),
            DocumentChunk(id=3, document_id=1, text="c", vec_distance=None),
        ]

        self.converter.retrieve(chunks)
        self.assertAlmostEqual(chunks[0].vec_similarity, 1 / (1 + 1.0))
        self.assertAlmostEqual(chunks[1].vec_similarity, 1 / (1 + 3.0))
        self.assertIsNone(chunks[2].vec_similarity)
