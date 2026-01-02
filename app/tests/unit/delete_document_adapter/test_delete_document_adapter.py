import json
import unittest
from unittest.mock import AsyncMock

from fastapi_msgspec.responses import MsgSpecJSONResponse

from application.documents.use_cases import DeleteDocumentUseCase
from infra.adapters.documents import DeleteDocumentAdapter
from domain.shared.exceptions import DatabaseException, UnexpectedException


class TestDeleteDocumentAdapter(unittest.IsolatedAsyncioTestCase):
    
    async def _get_response_content(
        self, 
        response: MsgSpecJSONResponse,
    ) -> str:
        
        return json.loads(response.body.decode("utf-8"))

    async def test_delete_document_success(self):
        use_case_mock: AsyncMock = AsyncMock(spec=DeleteDocumentUseCase)
        adapter: DeleteDocumentAdapter = DeleteDocumentAdapter(
            use_case=use_case_mock,
        )

        document_id: int = 123
        response: MsgSpecJSONResponse = await adapter.delete_document(
            document_id,
        )

        use_case_mock.execute.assert_awaited_once_with(document_id)
        self.assertEqual(response.status_code, 200)
        content: str = await self._get_response_content(response)
        self.assertEqual(content, "Документ успешно удален")

    async def test_delete_document_database_exception(self):
        use_case_mock: AsyncMock = AsyncMock(spec=DeleteDocumentUseCase)
        use_case_mock.execute.side_effect = DatabaseException()
        adapter: DeleteDocumentAdapter = DeleteDocumentAdapter(
            use_case=use_case_mock,
        )

        document_id: int = 123
        response: MsgSpecJSONResponse = await adapter.delete_document(
            document_id,
        )

        self.assertEqual(response.status_code, 500)
        content: str = await self._get_response_content(response)
        self.assertEqual(content, "Ошибка запроса, попробуйте позже")

    async def test_delete_document_unexpected_exception(self):
        use_case_mock: AsyncMock = AsyncMock(spec=DeleteDocumentUseCase)
        use_case_mock.execute.side_effect = UnexpectedException()
        adapter: DeleteDocumentAdapter = DeleteDocumentAdapter(
            use_case=use_case_mock,
        )

        document_id: int = 123
        response: MsgSpecJSONResponse = await adapter.delete_document(
            document_id,
        )

        self.assertEqual(response.status_code, 500)
        content: str = await self._get_response_content(response)
        self.assertEqual(
            content, 
            "Что то произошло не так при исполнении запроса",
        )
