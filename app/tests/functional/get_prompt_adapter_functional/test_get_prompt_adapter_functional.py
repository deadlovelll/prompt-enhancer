import unittest
from random import randint
from unittest.mock import patch
from uuid import uuid4

import msgspec
from fastapi_msgspec.responses import MsgSpecJSONResponse

from application.prompts.services import (
    Aggregator,
    ChunkRetriever,
    ResultRanker,
    TextSearcher,
    VectorSearcher,
)
from application.prompts.use_cases import GetAnswerUseCase
from domain.document_chunks.services import (
    DocumentMerger,
    FinalScoreCalculator,
    RRFFuser,
    SignalNormalizer,
    VectorDistanceSimilarity,
)
from domain.prompts.services import PromptFormatter
from domain.prompts.services.text_sanitizer import TextSanitizer
from domain.shared.exceptions import DatabaseException, UnexpectedException
from domain.shared.services import ResultSorter, TopKSelector
from infra.adapters.prompts import GetPromptAdapter
from infra.db.text.client import TextDbClient
from infra.db.text.query import ActionCreator, SearchQueryBuilder
from infra.db.text.repository.document import TextDocumentRepository
from infra.db.vector.client import VectorDbClient
from infra.db.vector.query import (
    CreateDocumentChunkQuery,
    DeleteQuery,
    ListDocumentsQuery,
    TupleCreator,
)
from infra.db.vector.repository.document import VectorDocumentRepository
from infra.logger import Logger
from infra.utils import CrossEncoder, NewSentenceEmbedder
from infra.utils.embedder_cpp import embedder_cpp
from infra.utils.object_mapper import ObjectMapper
from infra.utils.tokenizer import Tokenizer
from tests.util import EMBEDDER_CPP


class TestGetPromptAdapterIntegration(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self) -> None:
        self.vector_client: VectorDbClient = VectorDbClient()
        await self.vector_client.startup()

        self.logger: Logger = Logger()
        self.text_client: TextDbClient = TextDbClient()
        await self.text_client.startup()
        self.text_index: str = "document_test"

        if not await self.text_client._client.indices.exists(
            index=self.text_index,
        ):
            await self.text_client._client.indices.create(
                index=self.text_index,
            )

        self.text_repo: TextDocumentRepository = TextDocumentRepository(
            client=self.text_client,
            search_query_builder=SearchQueryBuilder(),
            action_creator=ActionCreator(),
            logger=self.logger,
        )

        self.vector_repo: VectorDocumentRepository = VectorDocumentRepository(
            client=self.vector_client,
            object_mapper=ObjectMapper(),
            list_query=ListDocumentsQuery(),
            create_query=CreateDocumentChunkQuery(),
            delete_query=DeleteQuery(),
            tuple_creator=TupleCreator(),
            logger=self.logger,
        )

        self.tokenizer: Tokenizer = Tokenizer()
        self.embedder: embedder_cpp.Embedder = EMBEDDER_CPP
        self.vectorizer: NewSentenceEmbedder = NewSentenceEmbedder(
            tokenizer=self.tokenizer,
            embedder=self.embedder,
        )
        self.text_searcher: TextSearcher = TextSearcher(repo=self.text_repo)
        self.vector_searcher: VectorSearcher = VectorSearcher(
            repo=self.vector_repo,
            vectorizer=self.vectorizer,
        )
        self.chunk_retriever: ChunkRetriever = ChunkRetriever(
            text_searcher=self.text_searcher,
            vector_searcher=self.vector_searcher,
        )
        self.cross_encoder: CrossEncoder = CrossEncoder()
        self.result_ranker: ResultRanker = ResultRanker(self.cross_encoder)
        self.document_merger: DocumentMerger = DocumentMerger()
        self.signal_normalizer: SignalNormalizer = SignalNormalizer()
        self.rrf_fuser: RRFFuser = RRFFuser()
        self.vec_dis_sim: VectorDistanceSimilarity = VectorDistanceSimilarity()
        self.top_k_selector: TopKSelector = TopKSelector()
        self.final_score_calc: FinalScoreCalculator = FinalScoreCalculator()
        self.result_sorter: ResultSorter = ResultSorter()
        self.aggregator: Aggregator = Aggregator(
            result_ranker=self.result_ranker,
            document_merger=self.document_merger,
            signal_normalizer=self.signal_normalizer,
            rrf_fuser=self.rrf_fuser,
            vector_distance_similarity=self.vec_dis_sim,
            top_k_selector=self.top_k_selector,
            final_score_calculator=self.final_score_calc,
            result_sorter=self.result_sorter,
        )
        self.text_san: TextSanitizer = TextSanitizer()
        self.prompt_formatter: PromptFormatter = PromptFormatter(self.text_san)

        self.use_case: GetAnswerUseCase = GetAnswerUseCase(
            chunk_retriever=self.chunk_retriever,
            aggregator=self.aggregator,
            prompt_formatter=self.prompt_formatter,
        )

        self.adapter: GetPromptAdapter = GetPromptAdapter(self.use_case)

    async def asyncTearDown(self) -> None:
        await self.vector_client.shutdown()
        await self.text_client._client.indices.delete(index=self.text_index)
        await self.text_client._client.close()

    async def test_get_answer_returns_prompt(self) -> None:
        chunk_id: str = str(uuid4())
        document_id: int = randint(1000, 9999)

        await self.text_client._client.index(
            index=self.text_index,
            id="1",
            document={
                "document_id": document_id,
                "text": "FastAPI используется для построения API",
            },
        )
        await self.text_client._client.indices.refresh(index=self.text_index)

        chunks: list[tuple[str, str]] = [
            (chunk_id, "FastAPI используется для построения API"),
        ]
        vectors: list[list[float]] = [[0.1] * 384]
        await self.vector_repo.create(document_id, chunks, vectors)

        response: MsgSpecJSONResponse = await self.adapter.get_answer(
            "FastAPI",
        )
        self.assertIsInstance(response, MsgSpecJSONResponse)
        self.assertEqual(response.status_code, 200)

        body: dict[str, str] = msgspec.json.decode(response.body)
        self.assertIn("llm_prompt", body)
        self.assertIn("FastAPI", body["llm_prompt"])

    async def test_get_answer_raises_no_relevant_data(self) -> None:
        async with self.vector_client.pool.connection() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    "TRUNCATE TABLE documents RESTART IDENTITY CASCADE;",
                )
                await conn.commit()

        await self.text_client._client.delete_by_query(
            index=self.text_index,
            body={"query": {"match_all": {}}},
            refresh=True,
        )

        response: MsgSpecJSONResponse = await self.adapter.get_answer(
            "Fastapi",
        )
        self.assertEqual(response.status_code, 404)

        body = msgspec.json.decode(response.body)
        self.assertEqual(body, "Не найдено релевантной информации")

    async def test_get_prompt_raises_database_error(self) -> None:
        with patch(
            "application.prompts.use_cases.GetAnswerUseCase.execute",
            side_effect=DatabaseException("DB error"),
        ):
            response: MsgSpecJSONResponse = await self.adapter.get_answer(
                "FastAPI",
            )
            self.assertEqual(response.status_code, 500)
            body = msgspec.json.decode(response.body)
            self.assertEqual(body, "Ошибка запроса, попробуйте позже")

    async def test_get_prompt_raises_unexpected_error(self) -> None:
        with patch(
            "application.prompts.use_cases.GetAnswerUseCase.execute",
            side_effect=UnexpectedException("Boom"),
        ):
            response: MsgSpecJSONResponse = await self.adapter.get_answer(
                "FastAPI",
            )
            self.assertEqual(response.status_code, 500)
            body = msgspec.json.decode(response.body)
            self.assertEqual(
                body,
                "Что то произошло не так при исполнении запроса",
            )
