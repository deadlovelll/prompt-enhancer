import unittest

from infra.db.vector.repository.document.query import TupleCreator


class TestTupleCreator(unittest.TestCase):

    def setUp(self) -> None:
        self.creator = TupleCreator()

    def test_empty_inputs(self) -> None:
        semantic_chunks = []
        embeddings = []
        document_id = 1

        result = self.creator.create(semantic_chunks, embeddings, document_id)
        self.assertEqual(result, [])

    def test_single_chunk(self) -> None:
        semantic_chunks = [("c1", "Hello world")]
        embeddings = [[0.1, 0.2, 0.3]]
        document_id = 42

        result = self.creator.create(semantic_chunks, embeddings, document_id)
        expected = [("c1", "Hello world", "[0.1,0.2,0.3]", 42)]
        self.assertEqual(result, expected)

    def test_multiple_chunks(self) -> None:
        semantic_chunks: list[tuple[str, str]] = [
            ("c1", "Hello"), 
            ("c2", "World"),
        ]
        embeddings: list[list[float]] = [[0.1, 0.2], [0.3, 0.4]]
        document_id: int = 7

        result: list[tuple[str, str, str, int]] = self.creator.create(
            semantic_chunks, 
            embeddings, 
            document_id,
        )
        expected: list[tuple[str, str, str, int]] = [
            ("c1", "Hello", "[0.1,0.2]", 7),
            ("c2", "World", "[0.3,0.4]", 7),
        ]
        self.assertEqual(result, expected)

    def test_embedding_string_format(self) -> None:
        semantic_chunks: list[tuple[str, str]] = [("chunk1", "Test")]
        embeddings: list[list[float]] = [[1.0, 2.0, 3.0]]
        document_id: int = 99

        result: list[tuple[str, str, str, int]] = self.creator.create(
            semantic_chunks, 
            embeddings, 
            document_id,
        )
        self.assertIsInstance(result[0][2], str)
        self.assertEqual(result[0][2], "[1.0,2.0,3.0]")