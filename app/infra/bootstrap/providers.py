from collections.abc import AsyncGenerator

from dishka import (
    Provider,
    Scope,
    provide,
    provide_all,
)

from application.answers.services import (
    Aggregator,
    ResultRanker,
    TextSearcher,
    VectorSearcher,
)
from application.answers.use_cases import GetAnswerUseCase
from application.documents.use_cases import CreateDocumentUseCase
from domain.document_chunk.services import (
    DocumentMerger,
    FinalScoreCalculator,
    RRFFuser,
    SignalNormalizer,
    VectorDistanceSimilarity,
)
from domain.shared.services import (
    ResultSorter,
    TopKSelector,
)
from infra.adapters.answers import GetAnswerAdapter
from infra.adapters.documents import CreateDocumentAdapter
from infra.db.text.client import TextDbClient
from infra.db.text.repository.document import TextDocumentRepository
from infra.db.text.repository.document.query import SearchQueryBuilder
from infra.db.vector.client import VectorDbClient
from infra.db.vector.repository.document import VectorDocumentRepository
from infra.db.vector.repository.document.query import ListDocumentsQuery
from infra.utils import (
    CrossEncoder, 
    ObjectMapper, 
    TextTokenizer, 
    Vectorizer,
    FileMapper,
    Parser,
)


# Адаптеры - живут в рамках запроса
class AdapterProvider(Provider):
    scope = Scope.REQUEST
    adapters = provide_all(
        GetAnswerAdapter,
        CreateDocumentAdapter,
    )


# Юз кейсы - живут в рамках запроса
class UseCaseProvider(Provider):
    scope = Scope.REQUEST
    use_cases = provide_all(
        GetAnswerUseCase,
        CreateDocumentUseCase,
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
        TopKSelector,
        ResultSorter,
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
        FileMapper,
        Parser,
    )


# Зависимость клиента векторной бд
# - должен быть синглтоном
class VectorDbProvider(Provider):
    @provide(scope=Scope.APP)
    async def new_connection(self) -> AsyncGenerator[VectorDbClient]:
        client = VectorDbClient()
        await client.startup()
        yield client


# Зависимость клиента полнотекстовой бд
# - должен быть синглтоном
class TextDbProvider(Provider):
    @provide(scope=Scope.APP)
    async def new_connection(self) -> AsyncGenerator[TextDbClient]:
        client = TextDbClient()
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
    )
