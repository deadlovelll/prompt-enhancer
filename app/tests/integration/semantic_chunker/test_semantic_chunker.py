import unittest
import uuid

from application.documents.services.semantic_chunker import SemanticChunker
from infra.utils import (
    NewSentenceEmbedder,
    SentenceSegmenter,
    SimilarityCalculator,
    Tokenizer,
)
from tests.util import EMBEDDER_CPP


class TestSemanticChunkerIntegration(unittest.TestCase):

    def setUp(self) -> None:
        self.embedder: NewSentenceEmbedder = NewSentenceEmbedder(
            tokenizer=Tokenizer(),
            embedder=EMBEDDER_CPP,
        )
        self.segmenter: SentenceSegmenter = SentenceSegmenter()
        self.similarity_calculator: SimilarityCalculator = (
            SimilarityCalculator()
        )

        self.chunker = SemanticChunker(
            segmenter=self.segmenter,
            similarity_calculator=self.similarity_calculator,
            embedder=self.embedder,
        )

    def test_chunk_creates_semantic_chunks(self):
        sentences: list[str] = [
            f"Это предложение номер {i}. Оно достаточно длинное, "
            "чтобы набрать символы."
            for i in range(25)
        ]
        chunks: list[tuple[str, str]] = self.chunker.chunk(sentences)
        self.assertIsInstance(chunks, list)

        for chunk_id, text in chunks:
            self.assertIsInstance(chunk_id, str)
            self.assertIsInstance(text, str)
            uuid_obj: uuid.UUID = uuid.UUID(chunk_id)
            self.assertEqual(str(uuid_obj), chunk_id)

        chunk_ids: list[str] = [c[0] for c in chunks]
        self.assertEqual(len(set(chunk_ids)), len(chunks))

        for _, text in chunks:
            self.assertTrue(len(text) > 0)

        self.assertGreaterEqual(len(chunks), 2)
