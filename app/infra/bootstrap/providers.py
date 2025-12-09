from dishka import (
    Provider,
    Scope,
    provide_all,
)

from application.answers.use_cases import GetAnswerUseCase
from infra.adapters.answers import GetAnswerAdapter
from infra.utils import TextTokenizer, Vectorizer
from infra.db.text.client import TextDbClient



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
    
class InfraSingletonProvider(Provider):
    scope = Scope.APP
    
    modules = provide_all(
        TextTokenizer,
        Vectorizer,
    )
