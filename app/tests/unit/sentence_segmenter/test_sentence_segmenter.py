import unittest
import numpy as np

from infra.utils import SentenceSegmenter


class TestSentenceSegmenter(unittest.TestCase):

    def setUp(self):
        self.segmenter: SentenceSegmenter = SentenceSegmenter()

    def test_basic_segmentation(self):
        sentences: list[str] = [f"Sentence {i} " + "x"*50 for i in range(15)]
        similarities: np.ndarray  = np.ones(14)
        similarities[9] = -1.0  

        chunks: list[str] = self.segmenter.segment(sentences, similarities)
        self.assertGreaterEqual(len(chunks), 2)
        self.assertEqual(len(sentences), 15)

    def test_small_sentences_no_split(self):
        sentences: list[str] = ["A", "B", "C", "D"]
        similarities: np.ndarray = np.zeros(len(sentences) - 1)

        chunks: list[str] = self.segmenter.segment(sentences, similarities)

        self.assertEqual(len(chunks), 1)
        self.assertEqual(" ".join(sentences), chunks[0])

    def test_last_chunk_always_added(self):
        sentences: list[str] = [f"Sentence {i}" for i in range(12)]
        similarities: np.ndarray = np.ones(11) 

        chunks: list[str] = self.segmenter.segment(sentences, similarities)

        self.assertGreaterEqual(len(chunks), 1)
        self.assertTrue(chunks[-1].endswith("11"))

    def test_threshold_behavior(self):
        sentences: list[str] = [f"Sentence {i} " + "y"*50 for i in range(20)]
        similarities: np.ndarray = np.ones(19)
        similarities[10] = -1.0 

        chunks: list[str] = self.segmenter.segment(sentences, similarities)

        first_chunk_len: int = self.count_sentences(chunks[0], sentences)
        self.assertGreaterEqual(first_chunk_len, 10)

        total_sentences: int = sum(
            self.count_sentences(c, sentences) 
            for c in chunks
        )
        self.assertEqual(total_sentences, len(sentences))
        
    def count_sentences(
        self, 
        chunk: str, 
        original_sentences: list[str],
    ) -> int:
        
        return sum(1 for s in original_sentences if s in chunk)