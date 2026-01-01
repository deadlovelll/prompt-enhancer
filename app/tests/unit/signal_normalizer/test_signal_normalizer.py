import math
import statistics
import unittest

from domain.document_chunks.model import DocumentChunk
from domain.document_chunks.services import SignalNormalizer


class TestSignalNormalizer(unittest.TestCase):

    def setUp(self):
        self.normalizer = SignalNormalizer()

    def _chunk(
        self,
        bm25: float | None = None,
        vec: float | None = None,
    ) -> DocumentChunk:
        chunk = DocumentChunk(id="x", document_id=1, text="text")
        chunk.bm25_score = bm25
        chunk.vec_similarity = vec
        chunk.bm25_norm = None
        chunk.vec_norm = None
        return chunk

    def test_empty_chunks(self):
        chunks: list[DocumentChunk] = []
        self.normalizer.normalize(chunks)
        self.assertEqual(chunks, [])

    def test_only_bm25(self):
        chunks = [
            self._chunk(bm25=1.0),
            self._chunk(bm25=2.0),
            self._chunk(bm25=3.0),
        ]

        self.normalizer.normalize(chunks)

        values = [1.0, 2.0, 3.0]
        mean = statistics.mean(values)
        std = statistics.stdev(values)

        expected = [
            1 / (1 + math.exp(-(v - mean) / std))
            for v in values
        ]

        for c, e in zip(chunks, expected):
            self.assertAlmostEqual(c.bm25_norm, e)
            self.assertIsNone(c.vec_norm)

    def test_only_vec_similarity(self):
        chunks = [
            self._chunk(vec=0.1),
            self._chunk(vec=0.2),
            self._chunk(vec=0.3),
        ]

        self.normalizer.normalize(chunks)

        values = [0.1, 0.2, 0.3]
        mean = statistics.mean(values)
        std = statistics.stdev(values)

        expected = [
            1 / (1 + math.exp(-(v - mean) / std))
            for v in values
        ]

        for c, e in zip(chunks, expected):
            self.assertAlmostEqual(c.vec_norm, e)
            self.assertIsNone(c.bm25_norm)

    def test_mixed_chunks(self):
        chunks = [
            self._chunk(bm25=1.0, vec=0.1),
            self._chunk(bm25=None, vec=0.2),
            self._chunk(bm25=3.0, vec=None),
        ]

        self.normalizer.normalize(chunks)

        bm25_vals = [1.0, 3.0]
        vec_vals = [0.1, 0.2]

        bm25_mean = statistics.mean(bm25_vals)
        bm25_std = statistics.stdev(bm25_vals)

        vec_mean = statistics.mean(vec_vals)
        vec_std = statistics.stdev(vec_vals)

        expected_bm25 = [
            1 / (1 + math.exp(-(v - bm25_mean) / bm25_std))
            for v in bm25_vals
        ]
        expected_vec = [
            1 / (1 + math.exp(-(v - vec_mean) / vec_std))
            for v in vec_vals
        ]

        self.assertAlmostEqual(chunks[0].bm25_norm, expected_bm25[0])
        self.assertAlmostEqual(chunks[2].bm25_norm, expected_bm25[1])

        self.assertAlmostEqual(chunks[0].vec_norm, expected_vec[0])
        self.assertAlmostEqual(chunks[1].vec_norm, expected_vec[1])

    def test_single_value_std_fallback(self):
        chunks = [
            self._chunk(bm25=10.0),
        ]

        self.normalizer.normalize(chunks)

        # std = 1.0 по коду
        z = (10.0 - 10.0) / 1.0
        expected = 1 / (1 + math.exp(-z))

        self.assertAlmostEqual(chunks[0].bm25_norm, expected)

    def test_none_values_are_not_touched(self):
        chunks = [
            self._chunk(),
            self._chunk(),
        ]

        self.normalizer.normalize(chunks)

        for c in chunks:
            self.assertIsNone(c.bm25_norm)
            self.assertIsNone(c.vec_norm)

    def test_output_range_is_0_1(self):
        chunks = [
            self._chunk(bm25=-100.0),
            self._chunk(bm25=0.0),
            self._chunk(bm25=100.0),
        ]

        self.normalizer.normalize(chunks)

        for c in chunks:
            self.assertGreater(c.bm25_norm, 0.0)
            self.assertLess(c.bm25_norm, 1.0)
