from app.domain.document.model.model import Document
from infra.db.text.repository.document import TextDocumentRepository


class TextSearcher:
    """
    Модуль для полнотекстового поиска документов.

    Атрибуты:
        _repo (TextDocumentRepository): Репозиторий для работы с 
        текстовыми документами.
    """

    # Слоты для экономии памяти
    __slots__ = ('_repo')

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

    async def retrieve(self, tokens: list[str]) -> list[Document]:
        """
        Получает релевантные документы по списку токенов.

        Аргументы:
            tokens (list[str]): Список токенов, по которым производится 
            поиск.

        Возвращает:
            list[Document]: Список найденных документов, 
            отсортированных по релевантности.
        """
        # Получаем релевантную информацию из базы данных
        results: list[Document] = await self._repo.get(tokens)
        # Возвращаем результаты
        return results
