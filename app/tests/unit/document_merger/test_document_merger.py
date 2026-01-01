import unittest

from domain.document_chunks.model.model import DocumentChunk
from domain.document_chunks.services import DocumentMerger


class TestDocumentMerger(unittest.TestCase):

    def setUp(self):
        self.merger = DocumentMerger()

    def _chunk(
        self,
        id_: str,
        vec_distance: float | None = None,
        vec_rank: int | None = None,
    ) -> DocumentChunk:
        chunk = DocumentChunk(id=id_, document_id=1, text="text")
        chunk.vec_distance = vec_distance
        chunk.vec_rank = vec_rank
        return chunk

    def test_only_text_documents(self):
        text_docs = [
            self._chunk("1"),
            self._chunk("2"),
        ]

        result = self.merger.merge(text_docs, [])

        self.assertEqual(len(result), 2)
        self.assertCountEqual([c.id for c in result], ["1", "2"])

    def test_only_vector_documents(self):
        vector_docs = [
            self._chunk("1", vec_distance=0.1, vec_rank=1),
            self._chunk("2", vec_distance=0.2, vec_rank=2),
        ]

        result = self.merger.merge([], vector_docs)

        self.assertEqual(len(result), 2)
        self.assertCountEqual([c.id for c in result], ["1", "2"])

    def test_merge_same_id_updates_vector_fields(self):
        text_docs = [
            self._chunk("1"),
        ]

        vector_docs = [
            self._chunk("1", vec_distance=0.42, vec_rank=7),
        ]

        result = self.merger.merge(text_docs, vector_docs)

        self.assertEqual(len(result), 1)
        merged = result[0]

        self.assertEqual(merged.id, "1")
        self.assertEqual(merged.vec_distance, 0.42)
        self.assertEqual(merged.vec_rank, 7)

    def test_text_document_is_preserved(self):
        text_chunk = self._chunk("1")
        text_docs = [text_chunk]

        vector_docs = [
            self._chunk("1", vec_distance=0.3, vec_rank=3),
        ]

        result = self.merger.merge(text_docs, vector_docs)

        self.assertIs(result[0], text_chunk)

    def test_vector_only_document_is_added(self):
        text_docs = [
            self._chunk("1"),
        ]

        vector_docs = [
            self._chunk("2", vec_distance=0.9, vec_rank=9),
        ]

        result = self.merger.merge(text_docs, vector_docs)

        self.assertEqual(len(result), 2)
        ids = {c.id for c in result}
        self.assertSetEqual(ids, {"1", "2"})

    def test_duplicate_ids_inside_text_documents_last_wins(self):
        first = self._chunk("1")
        second = self._chunk("1")

        result = self.merger.merge([first, second], [])

        self.assertEqual(len(result), 1)
        self.assertIs(result[0], second)

    def test_duplicate_ids_inside_vector_documents_last_wins(self):
        first = self._chunk("1", vec_distance=0.1, vec_rank=1)
        second = self._chunk("1", vec_distance=0.2, vec_rank=2)

        result = self.merger.merge([], [first, second])

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].vec_distance, 0.2)
        self.assertEqual(result[0].vec_rank, 2)
