import unittest

from infra.db.text.query import ActionCreator


class TestActionCreator(unittest.TestCase):

    def setUp(self):
        self.creator = ActionCreator()
        self.document_id = 42
        self.semantic_chunks = [
            ("chunk1", "Text of chunk 1"),
            ("chunk2", "Text of chunk 2"),
        ]

    def test_create_returns_correct_structure(self):
        actions = self.creator.create(
            self.document_id,
            self.semantic_chunks,
            "document",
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
        actions = self.creator.create(self.document_id, [], "document")
        self.assertEqual(actions, [])
