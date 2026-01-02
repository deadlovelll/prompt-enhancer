import asyncio
import os

from dishka import AsyncContainer
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
import torch
import uvicorn
import uvloop

from config.settings import settings
from core.engine.model import App
from infra.bootstrap.ioc import create_container

asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())
torch.set_num_threads(os.cpu_count())

app_instance: App = App()
app: FastAPI = app_instance.app
container: AsyncContainer = create_container()
setup_dishka(container, app)

if settings.MODE == "DEV":
    if __name__ == "__main__":
        uvicorn.run("main:app")
