# import unittest

# from infra.db.vector.repository.document.query import ListDocumentsQuery


# class TestListDocumentsQuery(unittest.TestCase):

#     def setUp(self):
#         self.q: ListDocumentsQuery = ListDocumentsQuery()

#     def test_generates_valid_sql_structure(self):
#         vectors: list[list[float]] = [[1.0, 2.0], [3.5, 4.1]]

#         sql: str = self.q.get(vectors)

#         self.assertIn("WITH query_vectors", sql)
#         self.assertIn("VALUES", sql)
#         self.assertIn("SELECT", sql)
#         self.assertIn("FROM documents", sql)
#         self.assertIn("ORDER BY distance", sql)
#         self.assertIn("LIMIT 5", sql)

#     def test_formats_vectors_correctly(self):
#         vectors: list[list[float]] = [[0.1, 0.2, 0.3]]

#         sql: str = self.q.get(vectors)

#         self.assertIn("('[0.1,0.2,0.3]'::vector)", sql)

#     def test_multiple_vectors(self):
#         vectors: list[list[float]] = [[1, 2], [3, 4], [5, 6]]

#         sql: str = self.q.get(vectors)

#         self.assertIn("('[1,2]'::vector)", sql)
#         self.assertIn("('[3,4]'::vector)", sql)
#         self.assertIn("('[5,6]'::vector)", sql)

#         self.assertIn(
#             "('[1,2]'::vector),('[3,4]'::vector),('[5,6]::vector)",
#             sql.replace(" ", ""),
#         )

#     def test_raises_on_none(self):
#         with self.assertRaises(TypeError):
#             self.q.get(None)
