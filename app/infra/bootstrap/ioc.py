from dishka import AsyncContainer, make_async_container
from dishka.integrations.fastapi import FastapiProvider

from config.settings import Settings, settings
from infra.bootstrap.providers import (
    AdapterProvider,
    UseCaseProvider,
    InfraSingletonProvider,
)


def create_container() -> AsyncContainer:
    return make_async_container(
        FastapiProvider(),
        AdapterProvider(),
        UseCaseProvider(),
        InfraSingletonProvider(),
        context={Settings: settings},
    )
