import unittest
from types import SimpleNamespace

from core.constants.user import UserRole
from infra.db.vector.query import DeleteQuery


class TestDeleteQuery(unittest.TestCase):

    def setUp(self) -> None:
        self.query_generator: DeleteQuery = DeleteQuery()

    def test_get_returns_string(self) -> None:
        params: list[int] = []
        user: SimpleNamespace = SimpleNamespace(id=1, role=UserRole.USER)
        sql: str = self.query_generator.get(user, params)
        self.assertIsInstance(sql, str)

    def test_get_contains_delete_keyword(self) -> None:
        params: list[int] = []
        user: SimpleNamespace = SimpleNamespace(id=1, role=UserRole.USER)
        sql: str = self.query_generator.get(user, params)
        self.assertIn("DELETE", sql.upper())

    def test_get_contains_where_document_id(self) -> None:
        params: list[int] = []
        user: SimpleNamespace = SimpleNamespace(id=1, role=UserRole.USER)
        sql: str = self.query_generator.get(user, params)
        self.assertIn("document_id", sql)

    def test_get_is_parameterized(self) -> None:
        params: list[int] = []
        user: SimpleNamespace = SimpleNamespace(id=1, role=UserRole.USER)
        sql: str = self.query_generator.get(user, params)
        self.assertIn("%s", sql)
        
    def test_param_not_added_if_user_is_admin(self) -> None:
        params: list[int] = []
        user: SimpleNamespace = SimpleNamespace(
            id=1, 
            role=UserRole.ADMINISTRATOR,
        )
        sql: str = self.query_generator.get(user, params)
        self.assertIn("%s", sql)
        self.assertEqual(len(params), 0)
        
    def test_param_added_if_user_is_user(self) -> None:
        params: list[int] = []
        user: SimpleNamespace = SimpleNamespace(id=1, role=UserRole.USER)
        sql: str = self.query_generator.get(user, params)
        self.assertIn("%s", sql)
        self.assertEqual(len(params), 1)
        self.assertEqual(params[0], 1)
        
    def test_param_added_if_user_is_manager(self) -> None:
        params: list[int] = []
        user: SimpleNamespace = SimpleNamespace(id=1, role=UserRole.MANAGER)
        sql: str = self.query_generator.get(user, params)
        self.assertIn("%s", sql)
        self.assertEqual(len(params), 1)
        self.assertEqual(params[0], 1)