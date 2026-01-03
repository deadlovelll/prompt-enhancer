import importlib
from pathlib import Path
import tempfile
import types
import unittest
from unittest.mock import Mock

MODULE = "core.engine.meta"


class TestAppMeta(unittest.TestCase):

    def setUp(self):
        self.mod = importlib.import_module(MODULE)
        self._orig_importlib = getattr(self.mod, "importlib", None)
        self._orig_create = getattr(
            self.mod.AppMeta,
            "_create_router_classes",
            None,
        )
        self._orig_reorder = getattr(
            self.mod.AppMeta,
            "_reorder_routes_on_startup",
            None,
        )

    def tearDown(self):
        if self._orig_importlib is not None:
            self.mod.importlib = self._orig_importlib
        if self._orig_create is not None:
            self.mod.AppMeta._create_router_classes = self._orig_create
        if self._orig_reorder is not None:
            self.mod.AppMeta._reorder_routes_on_startup = self._orig_reorder

    def test_route_sort_key_prefers_static_over_dynamic(self):
        AppMeta = self.mod.AppMeta

        class R:
            def __init__(self, path):
                self.path = path

        r_dyn = R("/appeal/employee/{id}")
        r_static = R("/appeal/employee/stats")

        k_dyn = AppMeta._route_sort_key(r_dyn)
        k_static = AppMeta._route_sort_key(r_static)
        self.assertLess(k_static, k_dyn)

        r1 = R("/a/b/c")
        r2 = R("/a/{x}/c")
        self.assertLess(
            AppMeta._route_sort_key(r1),
            AppMeta._route_sort_key(r2),
        )

    def test_reorder_routes_on_startup_sorts_routes_in_place(self):
        AppMeta = self.mod.AppMeta

        class FakeRoute:
            def __init__(self, path):
                self.path = path

        class FakeRouterContainer:
            def __init__(self, routes):
                self.routes = routes

        class FakeApp:
            def __init__(self, routes):
                self.router = FakeRouterContainer(routes)

        routes = [
            FakeRoute("/a/{id}/c"),
            FakeRoute("/a/static/c"),
            FakeRoute("/b/{id}")]
        app = FakeApp(routes)

        AppMeta._reorder_routes_on_startup(app)

        sorted_paths = [r.path for r in app.router.routes]
        self.assertTrue(
            sorted_paths.index("/a/static/c")
            < sorted_paths.index("/a/{id}/c"),
        )


    def test_create_router_classes_discovers_nested_routers_using_importlib_stub(
        self,
    ):
        AppMeta = self.mod.AppMeta
        BaseRouter = self.mod.BaseRouter

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            api = tmp_path / "api"
            routers = api / "routers"
            users = routers / "users"
            admin = users / "admin"
            users.mkdir(parents=True, exist_ok=True)
            admin.mkdir(parents=True, exist_ok=True)

            (users / "router.py").write_text("# users router placeholder")
            (admin / "router.py").write_text("# admin router placeholder")

            mod_users = types.SimpleNamespace()
            UsersRouter = type(
                "UsersRouter",
                (BaseRouter,),
                {
                    "__init__": lambda self: setattr(
                        self,
                        "router",
                        "users_router",
                    ),
                },
            )
            mod_users.UsersRouter = UsersRouter

            mod_admin = types.SimpleNamespace()
            AdminRouter = type(
                "AdminRouter",
                (BaseRouter,),
                {
                    "__init__": lambda self: setattr(
                        self,
                        "router",
                        "admin_router",
                    ),
                },
            )
            mod_admin.AdminRouter = AdminRouter

            mapping = {
                "api.routers.users.router": mod_users,
                "api.routers.users.admin.router": mod_admin,
            }

            def fake_import_module(path):
                if path in mapping:
                    return mapping[path]
                raise ImportError(f"module {path} not found in fake mapping")

            self.mod.importlib = types.SimpleNamespace(
                import_module=fake_import_module,
            )

            classes = AppMeta._create_router_classes(
                base_path=routers,
                prefix_parts=None,
            )

            self.assertIn("/users", classes)
            self.assertIn("/users/admin", classes)
            self.assertEqual(classes["/users"], UsersRouter)
            self.assertEqual(classes["/users/admin"], AdminRouter)

    def test_create_router_classes_raises_when_module_has_no_router_class(
        self,
    ):
        AppMeta = self.mod.AppMeta

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            api = tmp_path / "api"
            routers = api / "routers"
            bad = routers / "bad"
            bad.mkdir(parents=True)

            (bad / "router.py").write_text("# no router class here")
            fake_mod = types.SimpleNamespace()
            fake_mod.SOMETHING = object()

            mapping = {"api.routers.bad.router": fake_mod}

            def fake_import_module(path):
                if path in mapping:
                    return mapping[path]
                raise ImportError()

            self.mod.importlib = types.SimpleNamespace(
                import_module=fake_import_module,
            )

            with self.assertRaises(RuntimeError):
                AppMeta._create_router_classes(base_path=routers)

    def test_metaclass_includes_routers_and_calls_reorder(self):
        AppMeta = self.mod.AppMeta

        class FakeRouterClass:
            def __init__(self):
                self.router = "router_object"

        fake_mapping = {"/u": FakeRouterClass, "/v": FakeRouterClass}

        self.mod.AppMeta._create_router_classes = classmethod(
            lambda cls, *a, **k: fake_mapping,
        )
        called = {"reordered": False}

        def fake_reorder(app):
            called["reordered"] = True

        self.mod.AppMeta._reorder_routes_on_startup = classmethod(
            lambda cls, app: fake_reorder(app),
        )

        fake_app = Mock()
        fake_app.router = types.SimpleNamespace(routes=[])
        fake_app.include_router = Mock()

        class Dummy(metaclass=AppMeta):
            app = fake_app

        calls = fake_app.include_router.call_args_list
        prefixes = {
            call.kwargs.get("prefix") or
            (call.args[1] if len(call.args) > 1 else call.args[0])
            for call in calls
        }
        self.assertTrue(
            any("/u" in str(call)
            for call in fake_app.include_router.call_args_list),
        )
        self.assertTrue(called["reordered"])
