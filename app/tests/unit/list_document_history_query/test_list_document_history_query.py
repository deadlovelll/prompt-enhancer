import unittest
from types import SimpleNamespace

from core.constants.user import UserRole
from infra.db.common.query import ListDocumentHistoryQuery


class TestListDocumentHistoryQuery(unittest.TestCase):
    
    def setUp(self) -> None:
        self.query: ListDocumentHistoryQuery = ListDocumentHistoryQuery()

    def test_admin_user_gets_all_documents(self) -> None:
        user: SimpleNamespace = SimpleNamespace(
            role=UserRole.ADMINISTRATOR,
            id=1,
        )
        params: list[str] = []

        sql: str = self.query.get(user, params)

        normalized_sql: str = sql.replace("\n", "").replace(" ", "")

        self.assertEqual(
            normalized_sql,
            "SELECT*FROMdocument_history",
        )
        self.assertEqual(params, [])

    def test_non_admin_user_gets_only_own_documents(self) -> None:
        user: SimpleNamespace = SimpleNamespace(
            role=UserRole.MANAGER,
            id=42,
        )
        params: list[str] = []

        sql: str = self.query.get(user, params)

        normalized_sql: str = sql.replace("\n", "").replace(" ", "")

        self.assertEqual(
            normalized_sql,
            "SELECT*FROMdocument_historyWHEREcreated_by=%s",
        )
        self.assertEqual(params, [42])

    def test_user_role_behaves_like_non_admin(self) -> None:
        user: SimpleNamespace = SimpleNamespace(
            role=UserRole.USER,
            id=99,
        )
        params: list[str] = []

        sql: str = self.query.get(user, params)

        normalized_sql: str = sql.replace("\n", "").replace(" ", "")

        self.assertIn("WHEREcreated_by=%s", normalized_sql)
        self.assertEqual(params, [99])
