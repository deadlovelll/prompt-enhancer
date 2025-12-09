from infra.utils.tokenizer import TextTokenizer


class GetAnswerUseCase:
    
    __slots__ = ('_tokenizer')

    def __init__(
        self,
        tokenizer: TextTokenizer,
    ) -> None:
        
        self._tokenizer = tokenizer
        
    async def execute(self, text: str) -> list[str]:
        tokens: list[str] = self._tokenizer.tokenize(text)