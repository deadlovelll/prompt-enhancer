import unittest
import numpy as np

from infra.utils.sentence_transformer import SentenceTranformer
from infra.utils import TextVecorizer


class TestChunkVectorizerIntegration(unittest.TestCase):

    def setUp(self) -> None:
        self.sentence_transformer = SentenceTranformer()
        self.vectorizer = TextVecorizer(self.sentence_transformer)

    def test_vectorize_basic(self):
        chunks = [
            "Hello world",
            "Another sentence",
        ]

        vectors = self.vectorizer.vectorize(chunks)

        self.assertEqual(len(vectors), 2)
        self.assertIsInstance(vectors[0], list)
        self.assertGreater(len(vectors[0]), 0)

    def test_output_dimension_is_constant(self):
        chunks1 = ["short text"]
        chunks2 = ["another text", "second one"]

        v1 = self.vectorizer.vectorize(chunks1)
        v2 = self.vectorizer.vectorize(chunks2)

        self.assertEqual(len(v1[0]), len(v2[0]))

    def test_vectors_are_normalized(self):
        chunks = ["normalization check"]

        vec = np.array(self.vectorizer.vectorize(chunks)[0])
        norm = np.linalg.norm(vec)

        self.assertAlmostEqual(norm, 1.0, places=5)

    def test_deterministic_for_same_input(self):
        chunks = ["same text"]

        v1 = self.vectorizer.vectorize(chunks)
        v2 = self.vectorizer.vectorize(chunks)

        self.assertEqual(v1, v2)

    def test_empty_input(self):
        vectors = self.vectorizer.vectorize([])

        self.assertEqual(vectors, [])

    def test_semantic_difference(self):
        v1 = np.array(self.vectorizer.vectorize(["cat"])[0])
        v2 = np.array(self.vectorizer.vectorize(["quantum mechanics"])[0])

        self.assertFalse(np.allclose(v1, v2))