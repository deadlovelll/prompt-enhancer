import unittest

from fastapi_msgspec.responses import MsgSpecJSONResponse

from core.engine.class_route import route


class TestRouteDecorator(unittest.TestCase):

    def test_route_info_added(self):
        @route("/test", ["GET"])
        def handler():
            return "ok"

        self.assertTrue(hasattr(handler, "_route_info"))
        self.assertIsInstance(handler._route_info, dict)

    def test_route_info_content(self):
        @route("/test", ["POST"])
        def handler():
            return "ok"

        route_info = handler._route_info
        self.assertEqual(route_info["path"], "/test")
        self.assertEqual(route_info["methods"], ["POST"])
        self.assertEqual(route_info["response_model"], MsgSpecJSONResponse)

    def test_multiple_methods(self):
        @route("/multi", ["GET", "POST"])
        def handler():
            return "ok"

        self.assertEqual(handler._route_info["methods"], ["GET", "POST"])

    def test_multiple_functions(self):
        @route("/a", ["GET"])
        def handler_a():
            return "a"

        @route("/b", ["POST"])
        def handler_b():
            return "b"

        self.assertEqual(handler_a._route_info["path"], "/a")
        self.assertEqual(handler_b._route_info["path"], "/b")

    def test_function_return(self):
        @route("/return", ["GET"])
        def handler():
            return 123

        self.assertEqual(handler(), 123)
