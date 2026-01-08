import unittest
from types import SimpleNamespace

from infra.db.common.query import DocumentHistoryTupleCreator


class TestTupleCreator(unittest.TestCase):
    
    def setUp(self) -> None:
        self.creator: DocumentHistoryTupleCreator = (
            DocumentHistoryTupleCreator()
        )

    def test_create_returns_list_of_tuple_int_str_int_str(self) -> None:
        user: SimpleNamespace = SimpleNamespace(
            id=10,
            name="John Doe",
        )
        document_id: int = 123
        document_name: str = "test_document.pdf"
        access_level: int = 100

        result: list[tuple[int, str, str, str]] = self.creator.create(
            user=user,
            document_id=document_id,
            document_name=document_name,
            access_level=access_level,
        )

        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 1)

        row: tuple[int, str, str, str] = result[0]
        self.assertIsInstance(row, tuple)
        self.assertEqual(len(row), 5)
        self.assertEqual(
            row,
            (
                document_id,
                document_name,
                user.id,
                user.name,
                access_level,
            ),
        )

    def test_create_does_not_mutate_user(self) -> None:
        user: SimpleNamespace = SimpleNamespace(
            id=1,
            name="Immutable User",
        )

        _ = self.creator.create(
            user=user,
            document_id=1,
            document_name="file.txt",
            access_level=100,
        )

        self.assertEqual(user.id, 1)
        self.assertEqual(user.name, "Immutable User")
