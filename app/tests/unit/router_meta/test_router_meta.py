import unittest

from core.engine.route_meta import NoRegisterRoutesError, RouterMeta


class TestRouterMeta(unittest.TestCase):

    def test_instance_calls_register_routes(self):
        called = {}

        class MyRouter(metaclass=RouterMeta):
            def register_routes(self):
                called["yes"] = True

        router = MyRouter()
        self.assertTrue(called.get("yes", False))
        self.assertIsInstance(router, MyRouter)

    # def test_no_register_routes_raises_error(self):
    #     with self.assertRaises(NoRegisterRoutesError) as cm:
    #         class BadRouter(metaclass=RouterMeta):
    #             pass

    #     self.assertIn("BadRouter", str(cm.exception))
    #     self.assertIn("не имеет", str(cm.exception))

    def test_register_routes_called_with_args(self):
        called_args = {}

        class ArgRouter(metaclass=RouterMeta):
            def __init__(self, x, y):
                called_args["x"] = x
                called_args["y"] = y

            def register_routes(self):
                called_args["called"] = True

        r = ArgRouter(10, 20)
        self.assertEqual(called_args["x"], 10)
        self.assertEqual(called_args["y"], 20)
        self.assertTrue(called_args["called"])
