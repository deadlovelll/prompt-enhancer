# import unittest
# from uuid import uuid4
# from random import randint

# from application.prompts.use_cases import GetAnswerUseCase
# from application.prompts.services import ChunkRetriever
# from application.prompts.services.aggregator import Aggregator
# from application.prompts.services.text_searcher import TextSearcher
# from application.prompts.services.vector_searcher import VectorSearcher
# from domain.prompts.services import PromptFormatter
# from domain.document_chunks.model.model import DocumentChunk
# from domain.shared.exceptions import NoRelevantDataException
# from application.prompts.services.result_ranker import ResultRanker
# from domain.document_chunks.services import (
#     DocumentMerger,
#     FinalScoreCalculator,
#     RRFFuser,
#     SignalNormalizer,
#     VectorDistanceSimilarity,
# )
# from domain.shared.services import ResultSorter, TopKSelector

# from infra.db.text.client import TextDbClient
# from infra.utils import NewSentenceEmbedder, CrossEncoder
# from infra.db.text.repository.document import TextDocumentRepository
# from infra.db.vector.client import VectorDbClient
# from infra.db.vector.repository.document import VectorDocumentRepository
# from infra.db.text.query import ActionCreator, SearchQueryBuilder
# from infra.utils.embedder_cpp import embedder_cpp
# from infra.utils.tokenizer import Tokenizer
# from infra.db.vector.query import (
#     CreateDocumentChunkQuery,
#     ListDocumentsQuery,
#     TupleCreator,
#     DeleteQuery,
# )
# from domain.prompts.services.text_sanitizer import TextSanitizer
# from infra.logger import Logger
# from infra.utils.object_mapper import ObjectMapper


# class TestGetAnswerUseCaseIntegration(unittest.IsolatedAsyncioTestCase):

#     async def asyncSetUp(self):
#         self.logger = Logger()
#         self.text_client = TextDbClient()
#         await self.text_client.startup()
#         self.text_index = "document_test"

#         if not await self.text_client._client.indices.exists(
#             index=self.text_index,
#         ):
#             await self.text_client._client.indices.create(
#                 index=self.text_index,
#             )

#         self.text_repo = TextDocumentRepository(
#             client=self.text_client,
#             search_query_builder=SearchQueryBuilder(),
#             action_creator=ActionCreator(),
#             logger=self.logger,
#         )

#         self.vector_client = VectorDbClient()
#         await self.vector_client.startup()

#         self.vector_repo = VectorDocumentRepository(
#             client=self.vector_client,
#             object_mapper=ObjectMapper(),
#             list_query=ListDocumentsQuery(),
#             create_query=CreateDocumentChunkQuery(),
#             delete_query=DeleteQuery(),
#             tuple_creator=TupleCreator(),
#             logger=self.logger,
#         )

#         self.tokenizer = Tokenizer()
#         self.embedder = embedder_cpp.Embedder()
#         self.vectorizer = NewSentenceEmbedder(
#             tokenizer=self.tokenizer,
#             embedder=self.embedder,
#         )
#         self.text_searcher = TextSearcher(
#             repo=self.text_repo,
#         )
#         self.vector_searcher = VectorSearcher(
#             repo=self.vector_repo,
#             vectorizer=self.vectorizer,
#         )
#         self.chunk_retriever = ChunkRetriever(
#             text_searcher=self.text_searcher,
#             vector_searcher=self.vector_searcher,
#         )
#         self.cross_encoder = CrossEncoder()
#         self.result_ranker = ResultRanker(self.cross_encoder)
#         self.document_merger = DocumentMerger()
#         self.signal_normalizer = SignalNormalizer()
#         self.rrf_fuser = RRFFuser()
#         self.vec_dis_sim = VectorDistanceSimilarity()
#         self.top_k_selector = TopKSelector()
#         self.final_score_calc = FinalScoreCalculator()
#         self.result_sorter = ResultSorter()
#         self.aggregator = Aggregator(
#             result_ranker=self.result_ranker,
#             document_merger=self.document_merger,
#             signal_normalizer=self.signal_normalizer,
#             rrf_fuser=self.rrf_fuser,
#             vector_distance_similarity=self.vec_dis_sim,
#             top_k_selector=self.top_k_selector,
#             final_score_calculator=self.final_score_calc,
#             result_sorter=self.result_sorter,
#         )
#         self.text_san = TextSanitizer()
#         self.prompt_formatter = PromptFormatter(self.text_san)

#         self.use_case = GetAnswerUseCase(
#             chunk_retriever=self.chunk_retriever,
#             aggregator=self.aggregator,
#             prompt_formatter=self.prompt_formatter,
#         )

#     async def asyncTearDown(self) -> None:
#         await self.vector_client.shutdown()
#         await self.text_client._client.indices.delete(
#             index=self.text_index,
#         )
#         await self.text_client._client.close()
        
#     async def test_execute_returns_prompt(self):
#         chunk_id: str = str(uuid4())
#         document_id = randint(1000, 9999)

#         await self.text_client._client.index(
#             index=self.text_index,
#             id="1",
#             document={
#                 "document_id": document_id,
#                 "text": "FastAPI используется для построения API",
#             },
#         )
#         await self.text_client._client.indices.refresh(index=self.text_index)

#         chunks = [(chunk_id, "FastAPI используется для построения API")]
#         vectors = [[0.1] * 384]

#         await self.vector_repo.create(document_id, chunks, vectors)

#         prompt = await self.use_case.execute("FastAPI")

#         self.assertIsInstance(prompt, str)
#         self.assertIn("FastAPI", prompt)