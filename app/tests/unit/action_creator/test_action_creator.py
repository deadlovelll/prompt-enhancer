import unittest
from types import SimpleNamespace

from core.constants.user import UserRole
from infra.db.text.query import ActionCreator


class TestActionCreator(unittest.TestCase):

    def setUp(self):
        self.creator: ActionCreator = ActionCreator()
        self.document_id: int = 42
        self.semantic_chunks: list[tuple[str, str]] = [
            ("chunk1", "Text of chunk 1"),
            ("chunk2", "Text of chunk 2"),
        ]
        self.user: SimpleNamespace = SimpleNamespace(
            id=1, 
            role=UserRole.USER,
            access_level=100,
        )

    def test_create_returns_correct_structure(self):
        actions: list[dict[str, str | dict[str, int | str]]]
        actions = self.creator.create(
            self.user,
            self.document_id,
            self.semantic_chunks,
            "document",
            100,
        )
        self.assertEqual(len(actions), len(self.semantic_chunks))

        for action, (chunk_id, text) in zip(actions, self.semantic_chunks):
            self.assertIn("_op_type", action)
            self.assertIn("_index", action)
            self.assertIn("_id", action)
            self.assertIn("_source", action)

            self.assertEqual(action["_op_type"], "index")
            self.assertEqual(action["_index"], "document")
            self.assertEqual(action["_id"], chunk_id)

            source = action["_source"]
            self.assertEqual(source["document_id"], self.document_id)
            self.assertEqual(source["text"], text)

    def test_create_with_empty_chunks(self):
        actions: list[dict[str, str | dict[str, int | str]]]
        actions = self.creator.create(
            self.user, 
            self.document_id, 
            [], 
            "document",
            100,
        )
        self.assertEqual(actions, [])
