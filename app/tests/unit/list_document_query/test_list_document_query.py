import unittest

from infra.db.vector.query import ListDocumentsQuery


class TestListDocumentsQuery(unittest.TestCase):

    def setUp(self):
        self.q: ListDocumentsQuery = ListDocumentsQuery()

    def test_generates_valid_sql_structure(self):
        vectors: list[list[float]] = [[1.0, 2.0], [3.5, 4.1]]
        sql: str = self.q.get(vectors)

        self.assertIn("WITH query_vectors", sql)
        self.assertIn("VALUES", sql)
        self.assertIn("SELECT", sql)
        self.assertIn("FROM documents", sql)
        self.assertIn("ORDER BY distance", sql)
        self.assertIn("LIMIT 5", sql)
        self.assertIn("WHERE d.access_level <= %s", sql)

    def test_formats_placeholders_correctly(self):
        vectors: list[list[float]] = [[0.1, 0.2, 0.3], [1.0, 2.0]]
        sql: str = self.q.get(vectors)

        num_placeholders: int = sql.count("(%s)")
        self.assertEqual(num_placeholders, len(vectors))

    def test_empty_vectors(self):
        vectors: list[list[float]] = []
        sql: str = self.q.get(vectors)
        self.assertIn("VALUES ", sql)
        self.assertEqual(sql.count("(%s)"), 0)

    def test_raises_on_none(self):
        with self.assertRaises(TypeError):
            self.q.get(None)