import unittest
import numpy as np
from infra.utils.sentence_transformer import SentenceTranformer
from infra.utils.sentence_embedder import SentenceEmbedder


class TestSentenceEmbedder(unittest.TestCase):

    def setUp(self):
        self.st_model: SentenceTranformer = SentenceTranformer()  
        self.embedder: SentenceEmbedder = SentenceEmbedder(self.st_model)

    def test_embed_output_type_and_shape(self):
        sentences = ["Hello world", "Testing embeddings"]
        embeddings = self.embedder.embed(sentences)

        self.assertIsInstance(embeddings, np.ndarray)

        self.assertEqual(embeddings.shape[0], len(sentences))
        self.assertEqual(len(embeddings.shape), 2) 

    def test_embed_normalization(self):
        sentences: list[str] = ["Hello world", "Test sentence"]
        embeddings = self.embedder.embed(sentences)

        norms = np.linalg.norm(embeddings, axis=1)
        for norm in norms:
            self.assertAlmostEqual(norm, 1.0, places=5)