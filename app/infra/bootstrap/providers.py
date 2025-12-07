from dishka import (
    AnyOf,
    Provider,
    Scope,
    WithParents,
    from_context,
    provide,
    provide_all,
)
from fastapi import Request

from application.answers.use_cases import GetAnswerUseCase
from config.settings import Settings
from infra.adapters.answers import GetAnswerAdapter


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
    