from collections.abc import AsyncGenerator, Iterable

from dishka import (
    Provider,
    Scope,
    provide,
    provide_all,
)

from application.documents.services import (
    ChunkDeleter,
    ChunkWriter,
    SemanticChunker,
    TextCreator,
    VectorCreator,
)
from application.documents.use_cases import (
    CreateDocumentUseCase,
    DeleteDocumentUseCase,
)
from application.document_uploads.use_cases import (
    ListDocumentUploadsUseCase,
)
from application.prompts.services import (
    Aggregator,
    ChunkRetriever,
    ResultRanker,
    TextSearcher,
    VectorSearcher,
)
from application.prompts.use_cases import GetAnswerUseCase
from domain.document_chunks.services import (
    DocumentMerger,
    FinalScoreCalculator,
    RRFFuser,
    SignalNormalizer,
    VectorDistanceSimilarity,
)
from domain.prompts.services import PromptFormatter, TextSanitizer
from domain.shared.services import (
    ResultSorter,
    SentenceTokenizer,
    TopKSelector,
)
from infra.adapters.documents import (
    CreateDocumentAdapter,
    DeleteDocumentAdapter,
    ListDocumentsAdapter,
)
from infra.adapters.prompts import GetPromptAdapter
from infra.auth import UserAuthenticator
from infra.clients.auth import AuthClient
from infra.db.text.client import TextDbClient
from infra.db.text.query import (
    ActionCreator,
    SearchQueryBuilder,
    TextDeleteQuery,
)
from infra.db.text.repository.document import TextDocumentRepository
from infra.db.vector.client import VectorDbClient
from infra.db.vector.query import (
    CreateDocumentChunkQuery,
    DeleteQuery,
    ListDocumentsQuery,
    TupleCreator,
)
from infra.db.vector.repository.document import VectorDocumentRepository
from infra.db.common.query import (
    ListDocumentHistoryQuery,
    CreateDocumentHistoryQuery,
    DeleteDocumentHistoryQuery,
    DocumentHistoryTupleCreator,
)
from infra.db.common.repository.document_history import (
    DocumentHistoryRepository,
)
from infra.logger import Logger
from infra.utils import (
    CrossEncoder,
    FileMapper,
    NewSentenceEmbedder,
    ObjectMapper,
    Parser,
    SentenceSegmenter,
    SimilarityCalculator,
    Tokenizer,
)
from infra.utils.embedder_cpp import embedder_cpp


# Адаптеры - живут в рамках запроса
class AdapterProvider(Provider):
    scope = Scope.REQUEST
    adapters = provide_all(
        GetPromptAdapter,
        CreateDocumentAdapter,
        DeleteDocumentAdapter,
        ListDocumentsAdapter,
    )


# Юз кейсы - живут в рамках запроса
class UseCaseProvider(Provider):
    scope = Scope.REQUEST
    use_cases = provide_all(
        GetAnswerUseCase,
        CreateDocumentUseCase,
        DeleteDocumentUseCase,
        ListDocumentUploadsUseCase,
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
        PromptFormatter,
    )

class DomainSingletonProvider(Provider):
    scope = Scope.APP
    modules = provide_all(
        SentenceTokenizer,
        TextSanitizer,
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
        ChunkWriter,
        SemanticChunker,
        TextCreator,
        ChunkRetriever,
        ChunkDeleter,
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
        VectorCreator,
        SentenceSegmenter,
        CreateDocumentChunkQuery,
        DeleteQuery,
        TupleCreator,
        ActionCreator,
        SimilarityCalculator,
        NewSentenceEmbedder,
        UserAuthenticator,
        TextDeleteQuery,
        DocumentHistoryRepository,
        DocumentHistoryTupleCreator,
        DeleteDocumentHistoryQuery,
        CreateDocumentHistoryQuery,
        ListDocumentHistoryQuery,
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


# Зависимость cpp эмбеддера
# - должен быть синглтоном
class EmbedderProvider(Provider):
    @provide(scope=Scope.APP)
    def new_embedder(self) -> Iterable[embedder_cpp.Embedder]:
        embedder = embedder_cpp.Embedder()
        yield embedder
        
        
# Зависимость auth-клиента
# - должна быть синглтоном 
class AuthClientProvider(Provider):
    @provide(scope=Scope.APP)
    async def new_auth_client(self) -> AsyncGenerator[AuthClient]:
        auth_client = AuthClient()
        await auth_client.startup()
        yield auth_client


# Зависимости инфраструктурного слоя
# - синглтоны
class InfraSingletonProvider(Provider):
    scope = Scope.APP
    modules = provide_all(
        CrossEncoder,
        Logger,
        Tokenizer,
    )
