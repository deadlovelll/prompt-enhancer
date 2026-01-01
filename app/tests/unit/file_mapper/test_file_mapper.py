import unittest
from io import BytesIO

from fastapi import UploadFile

from domain.documents.model import Document
from infra.utils.file_mapper import FileMapper
from infra.utils.object_mapper import ObjectMapper


class DummyObjectMapper(ObjectMapper):
    def map_from_raw(self, raw: dict, cls: type):
        return cls(
            id=raw["id"],
            name=raw["name"],
            content=raw["content"],
            content_type=raw["content_type"],
        )


class TestFileMapper(unittest.IsolatedAsyncioTestCase):

    async def test_file_mapping(self):
        file_content: bytes = b"Hello, world!"
        upload_file: UploadFile = UploadFile(
            filename="test.txt",
            file=BytesIO(file_content),
        )

        object_mapper: DummyObjectMapper = DummyObjectMapper()
        mapper = FileMapper(object_mapper)

        document: Document = await mapper.map(upload_file, file_id=123)

        self.assertIsInstance(document, Document)
        self.assertEqual(document.id, 123)
        self.assertEqual(document.name, "test.txt")
        self.assertEqual(document.content, file_content)
