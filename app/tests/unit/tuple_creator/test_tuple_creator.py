import unittest
from types import SimpleNamespace

from pgvector.psycopg import Vector

from core.constants.user import UserRole
from infra.db.vector.query import TupleCreator


class TestTupleCreator(unittest.TestCase):

    def setUp(self) -> None:
        self.creator: TupleCreator = TupleCreator()

    def test_empty_inputs(self) -> None:
        semantic_chunks: list[tuple[str, str]] = []
        embeddings: list[list[float]] = []
        document_id = 1
        user = SimpleNamespace(id=1, role=UserRole.MANAGER)
        
        result = self.creator.create(
            user, 
            semantic_chunks, 
            embeddings, 
            document_id,
            100,
        )
        self.assertEqual(result, [])

    def test_single_chunk(self) -> None:
        semantic_chunks: list[tuple[str, str]] = [("c1", "Hello world")]
        embeddings: list[list[float]] = [[0.1, 0.2, 0.3]]
        document_id: int = 42
        user: SimpleNamespace = SimpleNamespace(id=1, role=UserRole.MANAGER)

        result: list[tuple[str, str, Vector, int, int, int]] = (
            self.creator.create(
                user, 
                semantic_chunks, 
                embeddings, 
                document_id,
                100,
            )
        )
        expected: list[tuple[str, str, Vector, int, int, int]] = [
            ("c1", "Hello world", Vector([0.1, 0.2, 0.3]), 42, 1, 100)
        ]
        self.assertEqual(result, expected)

    def test_multiple_chunks(self) -> None:
        semantic_chunks: list[tuple[str, str]] = [
            ("c1", "Hello"),
            ("c2", "World"),
        ]
        embeddings: list[list[float]] = [[0.1, 0.2], [0.3, 0.4]]
        document_id: int = 7
        user: SimpleNamespace = SimpleNamespace(id=1, role=UserRole.MANAGER)

        result: list[tuple[str, str, Vector, int, int, int]] = (
            self.creator.create(
                user, 
                semantic_chunks, 
                embeddings, 
                document_id,
                100,
            )
        )
        expected: list[tuple[str, str, Vector, int, int, int]] = [
            ("c1", "Hello", Vector([0.1, 0.2]), 7, 1, 100),
            ("c2", "World", Vector([0.3, 0.4]), 7, 1, 100),
        ]
        self.assertEqual(result, expected)

    def test_embedding_string_format(self) -> None:
        semantic_chunks: list[tuple[str, str]] = [("chunk1", "Test")]
        embeddings: list[list[float]] = [[1.0, 2.0, 3.0]]
        document_id: int = 99

        user: SimpleNamespace = SimpleNamespace(id=1, role=UserRole.MANAGER)

        result: list[tuple[str, str, Vector, int, int, int]] = (
            self.creator.create(
                user, 
                semantic_chunks, 
                embeddings, 
                document_id,
                100,
            )
        )
        self.assertIsInstance(result[0][2], Vector)
        self.assertEqual(result[0][2].to_list(), [1.0, 2.0, 3.0])
