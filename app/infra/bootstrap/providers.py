from typing import AsyncGenerator

from dishka import (
    Provider,
    Scope,
    provide_all,
    provide,
)

from application.answers.services import (
    Aggregator,
    TextSearcher,
    VectorRanker,
    VectorSearcher,
)
from application.answers.use_cases import GetAnswerUseCase
from domain.document.services import (
    CombuRanker,
    DocumentMerger,
    RRFRanker,
    SignalNormalizer,
)
from infra.adapters.answers import GetAnswerAdapter
from infra.db.text.client import TextDbClient
from infra.db.text.repository.document import TextDocumentRepository
from infra.db.text.repository.document.query import SearchQueryBuilder
from infra.db.vector.client import VectorDbClient
from infra.db.vector.repository.document.query import ListDocumentsQuery
from infra.db.vector.repository.document import VectorDocumentRepository
from infra.utils import CrossEncoder, TextTokenizer, Vectorizer, ObjectMapper


class AdapterProvider(Provider):
    scope = Scope.REQUEST
    adapters = provide_all(
        GetAnswerAdapter,
    )


class UseCaseProvider(Provider):
    scope = Scope.REQUEST
    use_cases = provide_all(
        GetAnswerUseCase,
    )


class DomainModuleProvider(Provider):
    scope = Scope.REQUEST
    modules = provide_all(
        SignalNormalizer,
        RRFRanker,
        CombuRanker,
        DocumentMerger,
    )


class ApplicationModuleProvider(Provider):
    scope = Scope.REQUEST
    modules = provide_all(
        Aggregator,
        TextSearcher,
        VectorSearcher,
        VectorRanker,
    )


class InfraModulesProvider(Provider):
    scope = Scope.REQUEST
    modules = provide_all(
        TextDocumentRepository,
        VectorDocumentRepository,
        SearchQueryBuilder,
        ObjectMapper,
        ListDocumentsQuery,
    )
    
    
class VectorDbProvider(Provider):
    @provide(scope=Scope.APP)
    async def new_connection(self) -> AsyncGenerator[VectorDbClient]:
        client = VectorDbClient()
        await client.startup()
        yield client


class InfraSingletonProvider(Provider):
    scope = Scope.APP
    modules = provide_all(
        TextTokenizer,
        Vectorizer,
        CrossEncoder,
        TextDbClient,
    )