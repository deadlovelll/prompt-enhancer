import deal

from domain.user.model import User
from domain.document_chunks.model.model import DocumentChunk
from domain.shared.exceptions import DatabaseException, UnexpectedException
from infra.db.text.repository.document import TextDocumentRepository


class TextSearcher:
    """
    Модуль для полнотекстового поиска документов.

    Атрибуты:
        _repo (TextDocumentRepository): Репозиторий для работы с 
        текстовыми документами.
    """

    # Слоты для экономии памяти
    __slots__ = ("_repo")

    def __init__(
        self,
        repo: TextDocumentRepository,
    ) -> None:
        """
        Инициализация сервиса поиска.

        Аргументы:
            repo (TextDocumentRepository): Репозиторий для доступа к 
            текстовым документам.
        """
        # Полнотекстовый репозиторий
        self._repo: TextDocumentRepository = repo

    @deal.raises(
        DatabaseException,
        UnexpectedException,
    )
    async def retrieve(self, user: User, text: str) -> list[DocumentChunk]:
        """
        Получает релевантные документы по списку токенов.

        Аргументы:
            tokens (list[str]): Список токенов, по которым производится 
            поиск.

        Возвращает:
            list[DocumentChunk]: Список найденных документов, 
            отсортированных по релевантности.
        """
        # Получаем релевантную информацию из базы данных
        results: list[DocumentChunk] = await self._repo.get(user, text)
        # Возвращаем результаты
        return results
