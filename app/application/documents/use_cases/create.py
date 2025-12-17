from application.documents.services import SemanticChunker
from domain.document.model import Document
from domain.shared.services import SentenceTokenizer
from infra.utils import Parser


class CreateDocumentUseCase:
    
    __slots__ = ('_parser', '_tokenizer', '_semantic_chunker')
    
    def __init__(
        self,
        parser: Parser,
        tokenizer: SentenceTokenizer,
        semantic_chunker: SemanticChunker,
    ) -> None:
        
        self._parser: Parser = parser
        self._tokenizer: SentenceTokenizer = tokenizer
        self._semantic_chunker: SemanticChunker = semantic_chunker
        
    async def execute(self, document: Document) -> None:
        content: str  = await self._parser.parse(document)
        sentences: list[str] = self._tokenizer.tokenize(content)
        semantic_chunks: list[str] = self._semantic_chunker.chunk(sentences)