import unittest

from infra.db.vector.query import DeleteQuery


class TestDeleteQuery(unittest.TestCase):

    def setUp(self):
        self.query_generator: DeleteQuery = DeleteQuery()

    def test_get_returns_string(self):
        sql: str = self.query_generator.get()
        self.assertIsInstance(sql, str)

    def test_get_contains_delete_keyword(self):
        sql: str = self.query_generator.get()
        self.assertIn("DELETE", sql.upper())

    def test_get_contains_where_document_id(self):
        sql: str = self.query_generator.get()
        self.assertIn("document_id", sql)

    def test_get_is_parameterized(self):
        sql: str = self.query_generator.get()
        self.assertIn("%s", sql)
