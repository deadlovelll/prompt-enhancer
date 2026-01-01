import unittest
from unittest.mock import AsyncMock, MagicMock

from application.documents.use_cases import CreateDocumentUseCase
from domain.documents.model import Document
from domain.shared.exceptions import DatabaseException, EmptyDocumentException


class TestCreateDocumentUseCaseIntegrationMocks(
    unittest.IsolatedAsyncioTestCase,
):

    def setUp(self):
        self.parser = AsyncMock()
        self.tokenizer = MagicMock()
        self.chunker = MagicMock()
        self.writer = AsyncMock()

        self.use_case = CreateDocumentUseCase(
            parser=self.parser,
            tokenizer=self.tokenizer,
            semantic_chunker=self.chunker,
            chunk_writer=self.writer,
        )

        self.doc = Document(
            id=1,
            name="doc.txt",
            content=b"Some content",
            content_type="text/plain",
        )

    async def test_execute_success(self):
        self.parser.parse.return_value = "Parsed text"
        self.tokenizer.tokenize.return_value = ["Sentence 1", "Sentence 2"]
        self.chunker.chunk.return_value = [
            ("Sentence 1", "chunk1"),
            ("Sentence 2", "chunk2"),
        ]

        await self.use_case.execute(self.doc)

        self.parser.parse.assert_awaited_once_with(self.doc)
        self.tokenizer.tokenize.assert_called_once_with("Parsed text")
        self.chunker.chunk.assert_called_once_with(["Sentence 1", "Sentence 2"])
        self.writer.write.assert_awaited_once_with(
            self.doc.id,
            [("Sentence 1", "chunk1"), ("Sentence 2", "chunk2")],
        )

    async def test_execute_empty_document(self):
        self.parser.parse.return_value = ""
        self.tokenizer.tokenize.return_value = []

        with self.assertRaises(EmptyDocumentException):
            await self.use_case.execute(self.doc)

        self.writer.write.assert_not_awaited()

    async def test_execute_database_exception(self):
        self.parser.parse.return_value = "Some text"
        self.tokenizer.tokenize.return_value = ["Sentence"]
        self.chunker.chunk.return_value = [("Sentence", "chunk")]
        self.writer.write.side_effect = DatabaseException()

        with self.assertRaises(DatabaseException):
            await self.use_case.execute(self.doc)
