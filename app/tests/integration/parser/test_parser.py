import unittest
import asyncio
from unittest.mock import patch, MagicMock

import fitz

from domain.document.model import Document
from domain.shared.exceptions import EmptyDocumentException
from infra.utils import Parser


class TestParser(unittest.TestCase):
    
    def setUp(self):
        self.parser = Parser()
    
    def test_process_file_extracts_text(self):
        doc_bytes = fitz.open()
        page = doc_bytes.new_page()
        page.insert_text((72, 72), "Hello PDF")
        pdf_bytes = doc_bytes.write()
        doc_bytes.close()

        result = self.parser._process_file(pdf_bytes)
        self.assertIn("Hello PDF", result)

    def test_process_file_empty_raises(self):
        empty_pdf = fitz.open()
        empty_pdf.new_page()  # пустая страница
        pdf_bytes = empty_pdf.write()
        empty_pdf.close()

        with self.assertRaises(EmptyDocumentException):
            self.parser._process_file(pdf_bytes)

    def test_parse_async_cleans_text(self):
        doc_bytes = fitz.open()
        page = doc_bytes.new_page()
        page.insert_text((72, 72), "Hello World !")
        pdf_bytes = doc_bytes.write()
        doc_bytes.close()
        
        document = Document(
            id=1, 
            content=pdf_bytes, 
            content_type="pdf", 
            name="file",
        )

        text = asyncio.run(self.parser.parse(document))
        self.assertEqual(text, "Hello World !")

    @patch("fitz.open")
    def test_process_file_calls_fitz_open(self, mock_fitz_open):
        mock_doc = MagicMock()
        mock_doc.__iter__.return_value = [MagicMock(get_text=lambda: "text")]
        mock_fitz_open.return_value = mock_doc

        result = self.parser._process_file(b"fake bytes")
        self.assertEqual(result, "text")
        mock_fitz_open.assert_called_once()