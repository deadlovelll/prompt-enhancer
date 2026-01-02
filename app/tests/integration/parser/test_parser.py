import asyncio
import unittest
from unittest.mock import MagicMock, patch

import fitz
from fitz import Document, Page

from domain.documents.model import Document
from infra.utils import Parser


class TestParser(unittest.TestCase):

    def setUp(self):
        self.parser: Parser = Parser()

    def test_process_file_extracts_text(self):
        doc_bytes: Document = fitz.open()
        page: Page = doc_bytes.new_page()
        page.insert_text((72, 72), "Hello PDF")
        pdf_bytes: bytes = doc_bytes.write()
        doc_bytes.close()

        result: str = self.parser._process_file(pdf_bytes)
        self.assertIn("Hello PDF", result)

    def test_parse_async_cleans_text(self):
        doc_bytes: Document = fitz.open()
        page: Page = doc_bytes.new_page()
        page.insert_text((72, 72), "Hello PDF")
        pdf_bytes: bytes = doc_bytes.write()
        doc_bytes.close()

        document: Document = Document(
            id=1,
            content=pdf_bytes,
            content_type="pdf",
            name="file",
        )

        text: str = asyncio.run(self.parser.parse(document))
        self.assertEqual(text, "Hello World !")

    @patch("fitz.open")
    def test_process_file_calls_fitz_open(self, mock_fitz_open):
        mock_doc: MagicMock = MagicMock()
        mock_doc.__iter__.return_value = [MagicMock(get_text=lambda: "text")]
        mock_fitz_open.return_value = mock_doc

        result: str = self.parser._process_file(b"fake bytes")
        self.assertEqual(result, "text")
        mock_fitz_open.assert_called_once()
