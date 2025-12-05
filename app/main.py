import asyncio

import uvloop

from core.engine.model import App

asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())

app_instance = App()
app = app_instance.app
