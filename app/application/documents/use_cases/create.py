from domain.document.model import Document
from infra.utils import Parser, TextTokenizer


class CreateDocumentUseCase:
    
    __slots__ = ('_parser', '_tokenizer')
    
    def __init__(
        self,
        parser: Parser,
        tokenizer: TextTokenizer,
    ) -> None:
        
        self._parser: Parser = parser
        self._tokenizer: TextTokenizer = tokenizer
        
    async def execute(self, document: Document) -> None:
        content: str  = await self._parser.parse(document)
        tokens: list[str] = self._tokenizer.tokenize(content)
        print(tokens)