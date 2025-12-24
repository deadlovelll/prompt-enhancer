import unittest
from unittest.mock import AsyncMock

from fastapi_msgspec.responses import MsgSpecJSONResponse
import msgspec

from fastapi_msgspec.responses import MsgSpecJSONResponse
from infra.adapters.answers import GetAnswerAdapter
from application.answers.dto import GetDocumentDTO
from application.answers.use_cases import GetAnswerUseCase
from domain.document_chunk.model import DocumentChunk
from domain.shared.exceptions import (
    DatabaseException,
    UnexpectedException,
    NoRelevantDataException,
)
from infra.utils import ObjectMapper


class TestGetAnswerAdapter(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.use_case: AsyncMock = AsyncMock(spec=GetAnswerUseCase)
        self.object_mapper: AsyncMock = AsyncMock(spec=ObjectMapper)
        self.object_mapper.map_to_presentation = (
            lambda domain_obj, dto_class: GetDocumentDTO(
                text=domain_obj.text,
            )
        )
        self.adapter: GetAnswerAdapter = GetAnswerAdapter(
            use_case=self.use_case,
            object_mapper=self.object_mapper,
        )
        
    async def _decode_response(self, response: MsgSpecJSONResponse):
        return msgspec.json.decode(response.body)

    async def test_successful_mapping(self) -> None:
        documents: list[DocumentChunk] = [
            DocumentChunk(
                id="1", 
                document_id=10, 
                text="hello", 
                bm25_score=0.5, 
                bm25_rank=1
            )
        ]
        self.use_case.execute.return_value = documents

        response: MsgSpecJSONResponse = await self.adapter.get_answer(
            "test prompt",
        )
        body = await self._decode_response(response)

        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(body, list)
        self.assertIsInstance(body[0], dict)
        self.assertEqual(body[0]["text"], "hello")

    async def test_database_exception_returns_500(self) -> None:
        self.use_case.execute.side_effect = DatabaseException()
        response: MsgSpecJSONResponse = await self.adapter.get_answer(
            "test prompt",
        )
        body = await self._decode_response(response)

        self.assertEqual(response.status_code, 500)
        self.assertEqual(body, "Ошибка запроса, попробуйте позже")

    async def test_no_relevant_data_returns_404(self) -> None:
        self.use_case.execute.side_effect = NoRelevantDataException()
        response = await self.adapter.get_answer("test prompt")
        body = await self._decode_response(response)

        self.assertEqual(response.status_code, 404)
        self.assertEqual(body, "Не найдено релевантной информации")

    async def test_unexpected_exception_returns_500(self) -> None:
        self.use_case.execute.side_effect = UnexpectedException()
        response: MsgSpecJSONResponse = await self.adapter.get_answer(
            "test prompt",
        )
        body = await self._decode_response(response)

        self.assertEqual(response.status_code, 500)
        self.assertEqual(
            body, 
            "Что то произошло не так при исполнении запроса"
        )