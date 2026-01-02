import unittest
from unittest.mock import AsyncMock, MagicMock

from fastapi import UploadFile
from fastapi_msgspec.responses import MsgSpecJSONResponse
import msgspec

from domain.documents.model import Document
from domain.shared.exceptions import (
    DatabaseException,
    EmptyDocumentException,
    UnexpectedException,
)
from infra.adapters.documents.create import CreateDocumentAdapter


class TestCreateDocumentAdapterUnit(unittest.IsolatedAsyncioTestCase):

    def setUp(self) -> None:
        self.use_case = MagicMock()
        self.use_case.execute = AsyncMock()

        self.file_mapper = MagicMock()
        self.file_mapper.map = AsyncMock()

        self.adapter = CreateDocumentAdapter(
            use_case=self.use_case,
            file_mapper=self.file_mapper,
        )

        self.file = MagicMock(spec=UploadFile)
        self.document = MagicMock(spec=Document)

        self.file_mapper.map.return_value = self.document

    async def test_success(self):
        response = await self.adapter.create_document(
            file=self.file,
            file_id=1,
        )

        self.file_mapper.map.assert_awaited_once_with(self.file, 1)
        self.use_case.execute.assert_awaited_once_with(self.document)

        self.assertIsInstance(response, MsgSpecJSONResponse)
        self.assertEqual(response.status_code, 200)
        content = msgspec.json.decode(response.body)
        self.assertEqual(content, "Документ успешно загружен")

    async def test_database_exception(self):
        self.use_case.execute.side_effect = DatabaseException()

        response = await self.adapter.create_document(self.file, 1)

        self.assertEqual(response.status_code, 500)
        content = msgspec.json.decode(response.body)
        self.assertEqual(content, "Ошибка запроса, попробуйте позже")

    async def test_empty_document_exception(self):
        self.file_mapper.map.side_effect = EmptyDocumentException()

        response = await self.adapter.create_document(self.file, 1)

        self.assertEqual(response.status_code, 400)
        content = msgspec.json.decode(response.body)
        self.assertEqual(content, "Пустой документ")

    async def test_unexpected_exception(self):
        self.use_case.execute.side_effect = UnexpectedException()

        response = await self.adapter.create_document(self.file, 1)

        self.assertEqual(response.status_code, 500)
        content = msgspec.json.decode(response.body)
        self.assertEqual(
            content,
            "Что то произошло не так при исполнении запроса",
        )
