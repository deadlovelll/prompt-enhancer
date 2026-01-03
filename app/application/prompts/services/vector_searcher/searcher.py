import asyncio

import deal

from domain.user.model import User
from domain.shared.exceptions import DatabaseException, UnexpectedException
from domain.document_chunks.model.model import DocumentChunk
from infra.db.vector.repository.document import VectorDocumentRepository
from infra.utils import NewSentenceEmbedder


class VectorSearcher:
    """
    Сервис для поиска документов по векторному представлению токенов.

    Атрибуты:
        _vectorizer (Vectorizer): Сервис для преобразования токенов в 
        векторы.
        _repo (VectorDocumentRepository): Репозиторий для работы с 
        векторными документами.
    """

    # Слоты для экономии памяти
    __slots__ = ("_repo", "_vectorizer")

    def __init__(
        self,
        vectorizer: NewSentenceEmbedder,
        repo: VectorDocumentRepository,
    ) -> None:
        """
        Инициализация сервиса поиска по векторам.

        Аргументы:
            vectorizer (Vectorizer): Векторизатор токенов.
            repo (VectorDocumentRepository): Репозиторий для работы с 
            векторными документами.
        """
        # Векторизатор токенов
        self._vectorizer: NewSentenceEmbedder = vectorizer
        # Векторный репозиторий
        self._repo: VectorDocumentRepository = repo

    @deal.raises(
        DatabaseException,
        UnexpectedException,
    )
    async def retrieve(self, user: User, text: str) -> list[DocumentChunk]:
        """
        Получает релевантные документы по векторному представлению 
        токенов.

        Аргументы:
            tokens (list[str]): Список токенов для поиска.

        Возвращает:
            list[DocumentChunk]: Список найденных документов.
        """
        # Получаем действующий луп
        loop = asyncio.get_running_loop()
        # Запускаем подсчет векторов в неблокирующем потоке
        vector_list: list[list[float]] = await loop.run_in_executor( 
            None,
            self._vectorizer.embed,
            [text],
            True,  # type: ignore
        )
        # Получаем релевантную информацию из базы данных
        results: list[DocumentChunk] = await self._repo.get(user, vector_list)
        # Возвращаем результат
        return results
