import unittest
from unittest.mock import AsyncMock

from fastapi_msgspec.responses import MsgSpecJSONResponse
import msgspec

from application.prompts.dto import GetDocumentDTO
from application.prompts.use_cases import GetAnswerUseCase
from domain.document_chunks.model import DocumentChunk
from domain.shared.exceptions import (
    DatabaseException,
    NoRelevantDataException,
    UnexpectedException,
)
from infra.clients.auth import AuthClient
from infra.auth import UserAuthenticator
from infra.adapters.prompts import GetPromptAdapter
from infra.utils import ObjectMapper


class TestGetPromptAdapter(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.use_case: AsyncMock = AsyncMock(spec=GetAnswerUseCase)
        self.object_mapper: AsyncMock = AsyncMock(spec=ObjectMapper)
        self.mock_user_data = {
            "id": 1,
            "name": "John Doe",
            "email": "admin@email.com",
            "access_level": 100,
            "role": "administrator",
        }
        self.auth_client: AsyncMock = AsyncMock(spec=AuthClient)
        self.auth_client.get.return_value = self.mock_user_data
        self.user_auth: UserAuthenticator = UserAuthenticator(
            object_mapper=self.object_mapper,
            auth_client=self.auth_client,
        )
        self.adapter: GetPromptAdapter = GetPromptAdapter(
            use_case=self.use_case,
            user_authenticator=self.user_auth,
        )
        self.access_token: str = "fake-access-token"

    async def _decode_response(self, response: MsgSpecJSONResponse):
        return msgspec.json.decode(response.body)

    async def test_successful_mapping(self) -> None:
        documents: list[DocumentChunk] = [
            DocumentChunk(
                id="1",
                document_id=10,
                text="hello",
                bm25_score=0.5,
                bm25_rank=1,
            ),
        ]
        self.use_case.execute.return_value = documents

        response: MsgSpecJSONResponse = await self.adapter.get_prompt(
            self.access_token,
            "test prompt",
        )
        body = await self._decode_response(response)

        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(body, dict)
        self.assertTrue('llm_prompt' in body.keys())
        
    async def test_not_authenticated_return_403_user_not_found(self) -> None:
        self.auth_client.get.return_value = None
        response: MsgSpecJSONResponse = await self.adapter.get_prompt(
            self.access_token,
            "test prompt",
        )
        body = await self._decode_response(response)

        self.assertEqual(response.status_code, 403)
        self.assertEqual(body, "Пользователь не аутентифицирован")
        
    async def test_not_authenticated_return_403_at_not_provided(self) -> None:
        self.access_token = None
        response: MsgSpecJSONResponse = await self.adapter.get_prompt(
            self.access_token,
            "test prompt",
        )
        body = await self._decode_response(response)

        self.assertEqual(response.status_code, 403)
        self.assertEqual(body, "Пользователь не аутентифицирован")
        
    async def test_database_exception_returns_500(self) -> None:
        self.use_case.execute.side_effect = DatabaseException()
        response: MsgSpecJSONResponse = await self.adapter.get_prompt(
            self.access_token,
            "test prompt",
        )
        body = await self._decode_response(response)

        self.assertEqual(response.status_code, 500)
        self.assertEqual(body, "Ошибка запроса, попробуйте позже")

    async def test_no_relevant_data_returns_404(self) -> None:
        self.use_case.execute.side_effect = NoRelevantDataException()
        response = await self.adapter.get_prompt(
            self.access_token,
            "test prompt",
        )
        body = await self._decode_response(response)

        self.assertEqual(response.status_code, 404)
        self.assertEqual(body, "Не найдено релевантной информации")

    async def test_unexpected_exception_returns_500(self) -> None:
        self.use_case.execute.side_effect = UnexpectedException()
        response: MsgSpecJSONResponse = await self.adapter.get_prompt(
            self.access_token,
            "test prompt",
        )
        body = await self._decode_response(response)

        self.assertEqual(response.status_code, 500)
        self.assertEqual(
            body,
            "Что то произошло не так при исполнении запроса",
        )
