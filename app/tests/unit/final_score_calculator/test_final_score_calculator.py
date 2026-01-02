import unittest

from domain.document_chunks.model import DocumentChunk
from domain.document_chunks.services import FinalScoreCalculator


class TestFinalScoreCalculator(unittest.TestCase):

    def setUp(self):
        self.chunks: list[DocumentChunk] = [
            DocumentChunk(
                id=1,
                document_id=1,
                text="doc1",
                ce_score=0.8,
                fused_score=0.5,
                bm25_norm=0.3,
                vec_norm=0.1,
            ),
            DocumentChunk(
                id=2,
                document_id=1,
                text="doc2",
                ce_score=0.6,
                fused_score=0.7,
                bm25_norm=0.2,
                vec_norm=0.2,
            ),
            DocumentChunk(
                id=3,
                document_id=1,
                text="doc3",
                ce_score=None,
                fused_score=0.4,
                bm25_norm=None,
                vec_norm=None,
            ),
        ]
        self.calculator: FinalScoreCalculator = FinalScoreCalculator()

    def test_final_score_calculation_default_weights(self):
        self.calculator.calculate(self.chunks)
        self.assertAlmostEqual(
            self.chunks[0].final_score,
            0.7*0.8 + 0.2*0.5 + 0.05*0.3 + 0.05*0.1,
        )
        self.assertAlmostEqual(
            self.chunks[1].final_score,
            0.7*0.6 + 0.2*0.7 + 0.05*0.2 + 0.05*0.2,
        )
        self.assertAlmostEqual(
            self.chunks[2].final_score,
            0.7*0.0 + 0.2*0.4 + 0.05*0.0 + 0.05*0.0,
        )

    def test_final_score_calculation_custom_weights(self):
        self.calculator.calculate(
            self.chunks,
            w_ce=0.5,
            w_fused=0.3,
            w_bm25=0.15,
            w_vec=0.05,
        )
        self.assertAlmostEqual(
            self.chunks[0].final_score,
            0.5*0.8 + 0.3*0.5 + 0.15*0.3 + 0.05*0.1,
        )
        self.assertAlmostEqual(
            self.chunks[1].final_score,
            0.5*0.6 + 0.3*0.7 + 0.15*0.2 + 0.05*0.2,
        )
        self.assertAlmostEqual(
            self.chunks[2].final_score,
            0.5*0.0 + 0.3*0.4 + 0.15*0.0 + 0.05*0.0,
        )

    def test_final_score_with_all_none(self):
        chunks = [
            DocumentChunk(id=4, document_id=1, text="doc4"),
        ]
        self.calculator.calculate(chunks)
        self.assertEqual(chunks[0].final_score, 0.0)
