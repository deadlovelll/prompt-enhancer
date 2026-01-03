import unittest
from types import SimpleNamespace

from core.constants.user import UserRole
from infra.db.text.query.builder import SearchQueryBuilder
from infra.db.text.query.model import ElasticQuery


class TestSearchQueryBuilder(unittest.TestCase):

    def setUp(self) -> None:
        self.builder: SearchQueryBuilder = SearchQueryBuilder()
        self.user: SimpleNamespace = SimpleNamespace(
            id=1, 
            role=UserRole.ADMINISTRATOR,
            access_level=100,
        )

    def test_empty_tokens_returns_match_all(self) -> None:
        query: ElasticQuery = self.builder.build(self.user, "")

        self.assertIn("query", query)
        self.assertEqual(query["query"], {"match_all": {}})

    def test_min_should_match(self) -> None:
        cases: list[tuple[list[str], str]] = [
            (["one"], "100%"),
            (["one", "two"], "100%"),
            (["a", "b", "c"], "90%"),
            (["a", "b", "c", "d"], "75%"),
            (["a"] * 5, "75%"),
            (["a"] * 6, "60%"),
            (["a"] * 9, "60%"),
            (["a"] * 10, "50%"),
        ]

        for tokens, expected in cases:
            with self.subTest(tokens=tokens):
                text: str = " ".join(tokens)
                query: ElasticQuery = self.builder.build(self.user, text)
                msm: str = query["query"]["bool"]["minimum_should_match"]
                self.assertEqual(msm, expected)

    def test_should_clauses_structure(self) -> None:
        query: ElasticQuery = self.builder.build(
            self.user, 
            "как обучить нейросеть",
        )

        should: str = query["query"]["bool"]["should"]
        self.assertEqual(len(should), 3)

        types: set[str] = {list(clause.keys())[0] for clause in should}
        self.assertIn("match_phrase", types)
        self.assertIn("multi_match", types)

    def test_rescore_structure(self) -> None:
        query: ElasticQuery = self.builder.build(self.user, "машинное обучение")

        self.assertIn("rescore", query)
        rescore: dict = query["rescore"]

        self.assertIn("window_size", rescore)
        self.assertIn("query", rescore)
        self.assertIn("rescore_query", rescore["query"])

        self.assertEqual(rescore["window_size"], 50)

    def test_query_not_broken(self) -> None:
        query: ElasticQuery = self.builder.build(self.user, "тест поиска")

        self.assertIn("query", query)
        self.assertIsInstance(query["query"], dict)
        self.assertIn("bool", query["query"])
        self.assertIn("should", query["query"]["bool"])
        self.assertGreater(len(query["query"]["bool"]["should"]), 0)
