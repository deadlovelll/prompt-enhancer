import unittest
from types import SimpleNamespace

from core.constants.user import UserRole
from infra.db.common.query import DeleteDocumentHistoryQuery


class TestDeleteDocumentHistoryQuery(unittest.TestCase):
    def setUp(self) -> None:
        self.query: DeleteDocumentHistoryQuery = DeleteDocumentHistoryQuery()

    def test_admin_user_generates_sql_without_created_by_condition(
        self,
    ) -> None:
        
        user: SimpleNamespace = SimpleNamespace(
            role=UserRole.ADMINISTRATOR, 
            id=1
        )
        params: list[int | str] = [123]

        sql: str = self.query.get(user, params)

        normalized_sql: str = sql.replace("\n", "").replace(" ", "")

        self.assertIn(
            "DELETEFROMdocument_historyWHEREdocument_id=%s",
            normalized_sql,
        )
        self.assertNotIn("created_by", normalized_sql)
        self.assertIn("RETURNINGid", normalized_sql)
        self.assertEqual(params, [123])

    def test_non_admin_user_adds_created_by_condition(self) -> None:
        user: SimpleNamespace = SimpleNamespace(role=UserRole.MANAGER, id=42)
        params: list[int | str] = [123]

        sql: str = self.query.get(user, params)

        normalized_sql: str = sql.replace("\n", "").replace(" ", "")

        self.assertIn(
            "DELETEFROMdocument_historyWHEREdocument_id=%sANDcreated_by=%s",
            normalized_sql,
        )
        self.assertIn("RETURNINGid", normalized_sql)

        self.assertEqual(params, [123, 42])

    def test_user_role_behaves_like_non_admin(self) -> None:
        user: SimpleNamespace = SimpleNamespace(role=UserRole.USER, id=99)
        params: list[int | str] = [555]

        sql: str = self.query.get(user, params)

        normalized_sql: str = sql.replace("\n", "").replace(" ", "")
        self.assertIn("created_by=%s", normalized_sql)
        self.assertEqual(params, [555, 99])

    def test_returning_clause_is_always_present(self) -> None:
        user: SimpleNamespace = SimpleNamespace(
            role=UserRole.ADMINISTRATOR, 
            id=1,
        )
        params: list[int | str] = [1]

        sql: str = self.query.get(user, params)
        self.assertIn("RETURNING id", sql)
