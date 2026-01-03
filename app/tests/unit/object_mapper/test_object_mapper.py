import unittest
from dataclasses import dataclass

from msgspec.structs import Struct

from infra.utils import ObjectMapper


@dataclass
class UserDomain:
    id: int
    name: str
    email: str


class UserPresentation(Struct):
    id: int
    name: str


class TestObjectMapper(unittest.TestCase):
    def setUp(self):
        self.mapper = ObjectMapper()

    def test_map_from_raw(self):
        raw = {"id": 1, "name": "Tim", "email": "t@e.com"}

        result = self.mapper.map_from_raw(raw, UserDomain)

        self.assertIsInstance(result, UserDomain)
        self.assertEqual(result.id, 1)
        self.assertEqual(result.name, "Tim")
        self.assertEqual(result.email, "t@e.com")

    def test_map_to_presentation(self):
        domain = UserDomain(id=10, name="Alice", email="a@example.com")

        result = self.mapper.map_to_presentation(domain, UserPresentation)

        self.assertIsInstance(result, UserPresentation)
        self.assertEqual(result.id, 10)
        self.assertEqual(result.name, "Alice")

        self.assertFalse(hasattr(result, "email"))

    def test_map_to_domain(self):
        presentation = UserPresentation(id=3, name="Bob")

        class DomainWithOptional(UserDomain):
            email: str | None = "default@example.com"

        result = self.mapper.map_to_domain(presentation, DomainWithOptional)

        self.assertIsInstance(result, DomainWithOptional)
        self.assertEqual(result.id, 3)
        self.assertEqual(result.name, "Bob")
        self.assertEqual(result.email, None)
