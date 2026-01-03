import random
import unittest

from application.prompts.services import Aggregator, ResultRanker
from domain.document_chunks.model.model import DocumentChunk
from domain.document_chunks.services import (
    DocumentMerger,
    FinalScoreCalculator,
    RRFFuser,
    SignalNormalizer,
    VectorDistanceSimilarity,
)
from domain.shared.services import ResultSorter, TopKSelector
from infra.utils import CrossEncoder


class TestAggregatorIntegration(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.document_merger: DocumentMerger = DocumentMerger()
        self.vector_similarity: VectorDistanceSimilarity = (
            VectorDistanceSimilarity()
        )
        self.signal_normalizer: SignalNormalizer = SignalNormalizer()
        self.rrf_fuser: RRFFuser = RRFFuser()
        self.top_k_selector: TopKSelector = TopKSelector()
        self.final_score_calculator: FinalScoreCalculator = (
            FinalScoreCalculator()
        )
        self.result_sorter: ResultSorter = ResultSorter()
        self.result_ranker: ResultRanker = ResultRanker(
            cross_encoder=CrossEncoder(),
        )

        self.aggregator: Aggregator = Aggregator(
            result_ranker=self.result_ranker,
            document_merger=self.document_merger,
            signal_normalizer=self.signal_normalizer,
            rrf_fuser=self.rrf_fuser,
            vector_distance_similarity=self.vector_similarity,
            top_k_selector=self.top_k_selector,
            final_score_calculator=self.final_score_calculator,
            result_sorter=self.result_sorter,
        )

        self.text_docs: list[DocumentChunk] = [
            DocumentChunk(
                id=i,
                document_id=i,
                text=f"Text doc {i}",
                bm25_score=random.random(),
            )
            for i in range(5)
        ]
        self.vector_docs: list[DocumentChunk] = [
            DocumentChunk(
                id=i+5,
                document_id=i+5,
                text=f"Vector doc {i}",
                vec_similarity=random.random(),
            )
            for i in range(5)
        ]

    async def test_aggregate_results(self):
        query: str = "Test query"
        results: list[DocumentChunk] = await self.aggregator.aggregate_results(
            self.text_docs,
            self.vector_docs,
            query,
        )

        self.assertTrue(all(isinstance(doc, DocumentChunk) for doc in results))
        scores: list[float] = [
            getattr(doc, "final_score", 0.0)
            for doc in results
        ]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertLessEqual(len(results), 5)
