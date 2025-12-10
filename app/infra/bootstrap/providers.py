from dishka import (
    Provider,
    Scope,
    provide_all,
)

from application.answers.services import (
    Aggregator,
    TextSearcher,
    VectorSearcher,
    VectorRanker,
)
from application.answers.use_cases import GetAnswerUseCase
from domain.document.services import (
    SignalNormalizer,
    RRFRanker,
    CombuRanker,
    DocumentMerger,
)
from infra.adapters.answers import GetAnswerAdapter
from infra.db.text.client import TextDbClient
from infra.db.text.repository.document import TextDocumentRepository
from infra.db.text.repository.document.query import SearchQueryBuilder
from infra.db.vector.client import VectorDbClient
from infra.db.vector.repository.document import VectorDocumentRepository
from infra.utils import CrossEncoder, TextTokenizer, Vectorizer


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
    )

class InfraSingletonProvider(Provider):
    scope = Scope.APP
    modules = provide_all(
        TextTokenizer,
        Vectorizer,
        CrossEncoder,
        TextDbClient,
        VectorDbClient,
    )
