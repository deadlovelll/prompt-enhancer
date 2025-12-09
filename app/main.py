import asyncio

import uvloop
from dishka import AsyncContainer
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI

from core.engine.model import App
from infra.bootstrap.ioc import create_container

asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())

app_instance: App = App()
app: FastAPI = app_instance.app
container: AsyncContainer = create_container()
setup_dishka(container, app)
