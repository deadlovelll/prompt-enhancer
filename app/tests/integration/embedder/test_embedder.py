import unittest

import numpy as np

from infra.utils.embedder_cpp import embedder_cpp
from infra.utils.new_sentence_embedder import NewSentenceEmbedder
from infra.utils.tokenizer import Tokenizer
from tests.util import EMBEDDER_CPP


class TestNewSentenceEmbedderIntegration(unittest.TestCase):

    def setUp(self):
        self.tokenizer: Tokenizer = Tokenizer()
        self.embedder: embedder_cpp.Embedder = EMBEDDER_CPP
        self.sentence_embedder: NewSentenceEmbedder = NewSentenceEmbedder(
            tokenizer=self.tokenizer,
            embedder=self.embedder,
        )

        self.sentences: list[str] = [
            "This is a test sentence.",
            "Another sentence for embedding.",
            "Short sentence.",
        ]

    def test_embed_numpy(self):
        embeddings: np.ndarray = self.sentence_embedder.embed(self.sentences)
        self.assertIsInstance(embeddings, np.ndarray)
        self.assertEqual(embeddings.shape[0], len(self.sentences))
        self.assertGreater(embeddings.shape[1], 0)

    def test_embed_list(self):
        embeddings_list: list[list[float]] = self.sentence_embedder.embed(
            self.sentences,
            to_list=True,
        )
        self.assertIsInstance(embeddings_list, list)
        self.assertEqual(len(embeddings_list), len(self.sentences))
        for vec in embeddings_list:
            self.assertIsInstance(vec, list)
            self.assertGreater(len(vec), 0)
