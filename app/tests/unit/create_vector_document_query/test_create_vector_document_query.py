import unittest

from infra.db.vector.query import CreateDocumentChunkQuery


class TestCreateDocumentChunkQuery(unittest.TestCase):

    def test_get_returns_sql_string(self):
        query_gen: CreateDocumentChunkQuery = CreateDocumentChunkQuery()
        sql: str = query_gen.get()

        self.assertIsInstance(sql, str)

        self.assertIn("INSERT INTO documents", sql)
        self.assertIn(
            (
                "id, content, embedding, document_id, "
                "created_by, access_level"
            ).replace(" ", ""),
            sql.replace("\n", "").replace(" ", "")
        )
        self.assertIn("VALUES (%s, %s, %s, %s, %s, %s)", sql)