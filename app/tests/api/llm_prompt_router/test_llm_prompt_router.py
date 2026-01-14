import pytest

from dishka.integrations.fastapi import setup_dishka
from dishka import AsyncContainer
from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.routers.prompt import LLMPromptRouter
from infra.bootstrap.ioc import create_container

@pytest.fixture
def container() -> AsyncContainer:
    return create_container()

@pytest.fixture
def http_app(container: AsyncContainer) -> FastAPI:
    app: FastAPI = FastAPI()
    router: LLMPromptRouter = LLMPromptRouter()
    app.include_router(router=router.router)
    setup_dishka(container, app)
    return app

@pytest.fixture
def http_client(http_app: FastAPI) -> TestClient:
    return TestClient(http_app)

def test_get_prompt_no_relevant_chunks(http_client: TestClient):
    response = http_client.get("/?prompt=wedpkfspdfoijdfio")
    assert response.status_code == 404
    assert response.content == ""
