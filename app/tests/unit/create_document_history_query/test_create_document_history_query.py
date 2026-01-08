import unittest

from infra.db.common.query import CreateDocumentHistoryQuery


class TestCreateDocumentHistoryQuery(unittest.TestCase):
    
    def setUp(self) -> None:
        self.query: CreateDocumentHistoryQuery = CreateDocumentHistoryQuery()

    def test_get_returns_string(self) -> None:
        sql: str = self.query.get()

        self.assertIsInstance(sql, str)

    def test_insert_into_correct_table(self) -> None:
        sql: str = self.query.get()

        self.assertIn(
            "INSERT INTO document_history",
            sql,
        )

    def test_contains_expected_columns(self) -> None:
        sql: str = self.query.get()
        normalized_sql: str = sql.replace("\n", "").replace(" ", "")

        self.assertIn(
            (
                "(document_id,document_name,created_by,created_by_name,"
                "access_level)"
            ),
            normalized_sql,
        )

    def test_contains_correct_placeholders(self) -> None:
        sql: str = self.query.get()

        self.assertIn(
            "VALUES (%s, %s, %s, %s, %s)",
            sql.replace("\n", " ").strip(),
        )

    def test_does_not_use_documents_table(self) -> None:
        sql: str = self.query.get()

        self.assertNotIn(
            "INSERT INTO documents",
            sql,
        )