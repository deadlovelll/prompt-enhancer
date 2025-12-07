from fastapi import Response

from application.answers.use_cases import GetAnswerUseCase


class GetAnswerAdapter:
    
    __slots__ = ('_use_case')
    
    def __init__(
        self,
        use_case: GetAnswerUseCase,
    ) -> None:
        
        self._use_case = use_case
    
    async def get_answer(self) -> str:
        return 'hello'