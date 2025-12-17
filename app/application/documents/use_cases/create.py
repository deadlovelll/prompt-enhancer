from domain.document.model import Document
from domain.shared.services import SentenceTokenizer
from infra.utils import Parser


class CreateDocumentUseCase:
    
    __slots__ = ('_parser', '_tokenizer')
    
    def __init__(
        self,
        parser: Parser,
        tokenizer: SentenceTokenizer,
    ) -> None:
        
        self._parser: Parser = parser
        self._tokenizer: SentenceTokenizer = tokenizer
        
    async def execute(self, document: Document) -> None:
        content: str  = await self._parser.parse(document)
        tokens: list[str] = self._tokenizer.tokenize(content)
        print(tokens)