import unittest
from fastapi.routing import APIRouter
from api.routers.base.router import BaseRouter


class SimpleRouter(BaseRouter):
    def __init__(self):
        self.router = APIRouter()

    async def endpoint_func():
        return {"ok": True}
    
    
class BadRouter(BaseRouter):
    async def endpoint_func():
        return {}
    
    
class BadKeysRouter(BaseRouter):
    def __init__(self):
        self.router = APIRouter()


async def endpoint():
    return {}


class TestBaseRouter(unittest.TestCase):
    
    def setUp(self):
        self.SimpleRouter = SimpleRouter

    def test_register_http_route(self):
        r: SimpleRouter = self.SimpleRouter()

        async def endpoint():
            return {"ok": True}

        endpoint._route_info = {"path": "/test", "methods": ["GET"]}
        r.endpoint = endpoint
        r.register_routes()
        paths: list[str] = [route.path for route in r.router.routes]
        self.assertIn("/test", paths)

    def test_register_websocket_route(self):
        r: SimpleRouter = self.SimpleRouter()

        async def ws_endpoint(ws):
            await ws.accept()
            await ws.close()

        ws_endpoint._route_info = {
            "path": "/ws", 
            "is_websocket": True, 
            "description": "test ws",
        }
        r.ws_endpoint = ws_endpoint

        r.register_routes()

        paths: list[str] = [route.path for route in r.router.routes]
        self.assertIn("/ws", paths)

    def test_no_router_attribute_raises(self):
        bad: BadRouter = BadRouter()
        endpoint._route_info = {"path": "/test", "methods": ["GET"]}
        bad.endpoint_func = endpoint

        with self.assertRaises(AttributeError):
            bad.register_routes()

    def test_missing_route_keys_raises(self):
        bad: BadKeysRouter = BadKeysRouter()

        endpoint._route_info = {"methods": ["GET"]}
        bad.endpoint = endpoint

        with self.assertRaises(KeyError):
            bad.register_routes()