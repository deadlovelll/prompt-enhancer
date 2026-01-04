import deal

from application.documents.services import ChunkWriter, SemanticChunker
from core.constants.user import UserRole
from domain.documents.model import Document
from domain.shared.exceptions import (
    DatabaseException,
    EmptyDocumentException,
    NotPermittedException,
)
from domain.shared.services import SentenceTokenizer
from domain.user.model import User
from infra.utils import Parser


class CreateDocumentUseCase:
    """
    Use-case для создания документа: парсит исходный документ, 
    сегментирует текст на семантические чанки и сохраняет их в базу 
    данных.

    Атрибуты:
        _parser (Parser): сервис для извлечения текста из документа.
        _tokenizer (SentenceTokenizer): сервис для разбиения текста на 
        предложения.
        _semantic_chunker (SemanticChunker): сервис для разбиения текста
        на семантические чанки.
        _chunk_writer (ChunkWriter): сервис для записи чанков в базу 
        данных.
    """

    # Слоты для экономии памяти
    __slots__ = (
        "_chunk_writer",
        "_parser",
        "_semantic_chunker",
        "_tokenizer",
    )

    def __init__(
        self,
        parser: Parser,
        tokenizer: SentenceTokenizer,
        semantic_chunker: SemanticChunker,
        chunk_writer: ChunkWriter,
    ) -> None:
        """
        Инициализация use-case.

        Args:
            parser (Parser): экземпляр парсера документа.
            tokenizer (SentenceTokenizer): экземпляр токенизатора.
            semantic_chunker (SemanticChunker): экземпляр семантического
            чанкера.
            chunk_writer (ChunkWriter): экземпляр сервиса для записи 
            чанков.

        """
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
        NotPermittedException,
    )
    async def execute(
        self,
        user: User,
        document: Document,
        access_level: int,
    ) -> None:
        """
        Основной метод use-case. Последовательно выполняет следующие 
        шаги:
        
        1. Парсит документ для извлечения текстового контента.
        2. Разбивает текст на предложения с помощью токенизатора.
        3. Сегментирует предложения на семантические чанки.
        4. Сохраняет каждый чанк в базу данных с привязкой к 
        идентификатору документа.

        Args:
            user (User): Пользователь, инициировавший операцию загрузки 
            документа.
            document (Document): Документ, подлежащий обработке и 
            сохранению.
            access_level (int): Уровень доступа, с которым семантические
            чанки будут сохранены.

        Raises:
            DatabaseException: если произошла ошибка при записи чанков в
            базу данных.
            EmptyDocumentException: если документ пустой или не содержит
            текста.
            NotPermittedException: если пользователь имеет роль USER.

        """
        # Если у пользователя роль обычного пользователя
        # или указанный уровень доступа выше указанного у пользователя 
        # - он не имеет права на загрузку документа
        if (
            user.role == UserRole.USER 
            or 
            (
                user.access_level < access_level 
                and user.role != UserRole.ADMINISTRATOR
            )
        ):
            raise NotPermittedException()
        
        # Парсим документ
        content: str  = await self._parser.parse(document)
        # Если документ пустой - прокидываем исключение
        if not content:
            raise EmptyDocumentException()
        # Получаем предложения из текста
        sentences: list[str] = self._tokenizer.tokenize(content)
        # Получаем семантические чанки текста
        semantic_chunks: list[tuple[str, str]] = (
            self._semantic_chunker.chunk(sentences)
        )
        # Записываем чанки в базу данных
        await self._chunk_writer.write(
            user,
            document.id,
            document.name,
            semantic_chunks,
            access_level,
        )
