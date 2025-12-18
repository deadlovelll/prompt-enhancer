import deal

from application.documents.services import SemanticChunker, ChunkWriter
from domain.document.model import Document
from domain.shared.services import SentenceTokenizer
from domain.shared.exceptions import DatabaseException, EmptyDocumentException
from infra.utils import Parser


class CreateDocumentUseCase:
    
    # Слоты для экономии памяти 
    __slots__ = (
        '_parser', 
        '_tokenizer', 
        '_semantic_chunker', 
        '_chunk_writer',
    )
    
    def __init__(
        self,
        parser: Parser,
        tokenizer: SentenceTokenizer,
        semantic_chunker: SemanticChunker,
        chunk_writer: ChunkWriter,
    ) -> None:
        
        # Парсер документов
        self._parser: Parser = parser
        # Токенизатор для текста
        self._tokenizer: SentenceTokenizer = tokenizer
        # Семантический чанкер
        self._semantic_chunker: SemanticChunker = semantic_chunker
        # Модуль записи чанков в базы данных
        self._chunk_writer: ChunkWriter = chunk_writer
    
    @deal.raises(
        DatabaseException,
        EmptyDocumentException,
    )
    async def execute(self, document: Document) -> None:
        # Парсим документ 
        content: str  = await self._parser.parse(document)
        # Получаем предложения из текста
        sentences: list[str] = self._tokenizer.tokenize(content)
        # Получаем семантические чанки текста
        semantic_chunks: list[tuple[str, str]] = (
            self._semantic_chunker.chunk(sentences)
        )
        # Записываем чанки в базу данных
        await self._chunk_writer.write(document.id, semantic_chunks)