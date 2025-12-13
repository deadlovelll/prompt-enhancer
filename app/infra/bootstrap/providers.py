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
    VectorSearcher,
    ResultRanker,
)
from application.answers.use_cases import GetAnswerUseCase
from domain.document.services import (
    DocumentMerger,
    RRFFuser,
    SignalNormalizer,
    VectorDistanceSimilarity,
    FinalScoreCalculator,
)
from infra.adapters.answers import GetAnswerAdapter
from infra.db.text.client import TextDbClient
from infra.db.text.repository.document import TextDocumentRepository
from infra.db.text.repository.document.query import SearchQueryBuilder
from infra.db.vector.client import VectorDbClient
from infra.db.vector.repository.document.query import ListDocumentsQuery
from infra.db.vector.repository.document import VectorDocumentRepository
from infra.utils import CrossEncoder, TextTokenizer, Vectorizer, ObjectMapper


# Адаптеры - живут в рамках запроса
class AdapterProvider(Provider):
    scope = Scope.REQUEST
    adapters = provide_all(
        GetAnswerAdapter,
    )


# Юз кейсы - живут в рамках запроса
class UseCaseProvider(Provider):
    scope = Scope.REQUEST
    use_cases = provide_all(
        GetAnswerUseCase,
    )


# Зависимости доменного слоя
# - живут в рамках запроса
class DomainModuleProvider(Provider):
    scope = Scope.REQUEST
    modules = provide_all(
        SignalNormalizer,
        RRFFuser,
        VectorDistanceSimilarity,
        DocumentMerger,
        FinalScoreCalculator,
    )


# Зависимости слоя приложения
# - живут в рамках запроса
class ApplicationModuleProvider(Provider):
    scope = Scope.REQUEST
    modules = provide_all(
        Aggregator,
        TextSearcher,
        VectorSearcher,
        ResultRanker,
    )


# Зависимости инфраструктурного слоя
# - живут в рамках запроса
class InfraModulesProvider(Provider):
    scope = Scope.REQUEST
    modules = provide_all(
        TextDocumentRepository,
        VectorDocumentRepository,
        SearchQueryBuilder,
        ObjectMapper,
        ListDocumentsQuery,
    )
    

# Зависимость клиента векторной бд 
# - должен быть синглтон
class VectorDbProvider(Provider):
    @provide(scope=Scope.APP)
    async def new_connection(self) -> AsyncGenerator[VectorDbClient]:
        client = VectorDbClient()
        await client.startup()
        yield client

# Зависимости инфраструктурного слоя
# - синглтоны
class InfraSingletonProvider(Provider):
    scope = Scope.APP
    modules = provide_all(
        TextTokenizer,
        Vectorizer,
        CrossEncoder,
        TextDbClient,
    )