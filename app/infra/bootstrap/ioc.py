from dishka import AsyncContainer, make_async_container
from dishka.integrations.fastapi import FastapiProvider

from config.settings import Settings, settings
from infra.bootstrap.providers import (
    AdapterProvider,
    ApplicationModuleProvider,
    DomainModuleProvider,
    InfraModulesProvider,
    InfraSingletonProvider,
    SentenceTransformerProvider,
    TextDbProvider,
    UseCaseProvider,
    VectorDbProvider,
    DomainSingletonProvider,
    EmbedderProvider,
)


def create_container() -> AsyncContainer:
    # Регистрируем всех провайдеров для
    # корректной инициализации di
    return make_async_container(
        FastapiProvider(),
        AdapterProvider(),
        UseCaseProvider(),
        InfraSingletonProvider(),
        ApplicationModuleProvider(),
        InfraModulesProvider(),
        DomainModuleProvider(),
        VectorDbProvider(),
        TextDbProvider(),
        SentenceTransformerProvider(),
        DomainSingletonProvider(),
        EmbedderProvider(),
        context={Settings: settings},
    )
