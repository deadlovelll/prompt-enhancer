import asyncio

import uvloop
from fastapi import FastAPI

from core.engine.model import App

asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())

app_instance: App = App()
app: FastAPI = app_instance.app
