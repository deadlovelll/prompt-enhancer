import unittest
from unittest.mock import AsyncMock, MagicMock
from types import SimpleNamespace

from application.documents.use_cases import CreateDocumentUseCase
from core.constants.user import UserRole
from domain.documents.model import Document
from domain.shared.exceptions import (
    DatabaseException, 
    EmptyDocumentException,
    NotPermittedException,
)


class TestCreateDocumentUseCaseIntegrationMocks(
    unittest.IsolatedAsyncioTestCase,
):

    def setUp(self) -> None:
        self.parser: AsyncMock = AsyncMock()
        self.tokenizer: AsyncMock = MagicMock()
        self.chunker: AsyncMock = MagicMock()
        self.writer: AsyncMock = AsyncMock()

        self.use_case: CreateDocumentUseCase = CreateDocumentUseCase(
            parser=self.parser,
            tokenizer=self.tokenizer,
            semantic_chunker=self.chunker,
            chunk_writer=self.writer,
        )

        self.doc: Document = Document(
            id=1,
            name="doc.txt",
            content=b"Some content",
            content_type="text/plain",
        )
        self.user: SimpleNamespace = SimpleNamespace(
            id=1, 
            role=UserRole.ADMINISTRATOR,
            access_level=100,
        )
    
    async def test_execute_success(self) -> None:
        self.parser.parse.return_value = "Parsed text"
        self.tokenizer.tokenize.return_value = ["Sentence 1", "Sentence 2"]
        self.chunker.chunk.return_value = [
            ("Sentence 1", "chunk1"),
            ("Sentence 2", "chunk2"),
        ]

        await self.use_case.execute(self.user, self.doc, 100)

        self.parser.parse.assert_awaited_once_with(self.doc)
        self.tokenizer.tokenize.assert_called_once_with("Parsed text")
        self.chunker.chunk.assert_called_once_with(["Sentence 1", "Sentence 2"])
        self.writer.write.assert_awaited_once_with(
            self.user,
            self.doc.id,
            "doc.txt",
            [("Sentence 1", "chunk1"), ("Sentence 2", "chunk2")],
            100,
        )
        
    async def test_execute_with_user_role(self) -> None:
        self.user: SimpleNamespace = SimpleNamespace(
            id=1, 
            role=UserRole.USER,
            access_level=100,
        )
        with self.assertRaises(NotPermittedException):
            await self.use_case.execute(self.user, self.doc, 100)
            
    async def test_execute_with_manager_role(self) -> None:
        self.user: SimpleNamespace = SimpleNamespace(
            id=1, 
            role=UserRole.MANAGER,
            access_level=100,
        )
        await self.use_case.execute(self.user, self.doc, 100)
        
    async def test_execute_with_manager_role_but_lower_access_level(
        self,
    ) -> None:
        self.user: SimpleNamespace = SimpleNamespace(
            id=1, 
            role=UserRole.MANAGER,
            access_level=10,
        )
        with self.assertRaises(NotPermittedException):
            await self.use_case.execute(self.user, self.doc, 100)
            
    async def test_execute_with_admin_role_but_lower_access_level(
        self,
    ) -> None:
        self.user: SimpleNamespace = SimpleNamespace(
            id=1, 
            role=UserRole.ADMINISTRATOR,
            access_level=10,
        )
        await self.use_case.execute(self.user, self.doc, 100)

    async def test_execute_empty_document(self) -> None:
        self.parser.parse.return_value = ""
        self.tokenizer.tokenize.return_value = []

        with self.assertRaises(EmptyDocumentException):
            await self.use_case.execute(self.user, self.doc, 100)

        self.writer.write.assert_not_awaited()

    async def test_execute_database_exception(self) -> None:
        self.parser.parse.return_value = "Some text"
        self.tokenizer.tokenize.return_value = ["Sentence"]
        self.chunker.chunk.return_value = [("Sentence", "chunk")]
        self.writer.write.side_effect = DatabaseException()

        with self.assertRaises(DatabaseException):
            await self.use_case.execute(self.user, self.doc, 100)
