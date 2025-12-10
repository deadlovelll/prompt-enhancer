from dishka import AsyncContainer, make_async_container
from dishka.integrations.fastapi import FastapiProvider

from config.settings import Settings, settings
from infra.bootstrap.providers import (
    AdapterProvider,
    ApplicationModuleProvider,
    DomainModuleProvider,
    InfraModulesProvider,
    InfraSingletonProvider,
    UseCaseProvider,
)


def create_container() -> AsyncContainer:
    return make_async_container(
        FastapiProvider(),
        AdapterProvider(),
        UseCaseProvider(),
        InfraSingletonProvider(),
        ApplicationModuleProvider(),
        InfraModulesProvider(),
        DomainModuleProvider(),
        context={Settings: settings},
    )
