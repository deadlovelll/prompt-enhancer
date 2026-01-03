import deal

from domain.user.model import User
from domain.shared.exceptions import DatabaseException, UnexpectedException
from infra.db.text.repository.document import TextDocumentRepository


class TextCreator:
    """
    Сервис для создания семантических чанков документа
    и сохранения их в полнотекстовую базу данных.
    """

    def __init__(
        self,
        repo: TextDocumentRepository,
    ) -> None:
        """
        Инициализация сервиса.

        Args:
            repo (TextDocumentRepository): Репозиторий для работы с 
            полнотекстовой базой данных.

        """
        # Репозиторий для работы с полнотекстовой
        # базой данных
        self._repo: TextDocumentRepository = repo

    @deal.raises(
        DatabaseException,
        UnexpectedException,
    )
    async def create(
        self,
        user: User,
        document_id: int,
        semantic_chunks: list[tuple[str, str]],
        access_level: int,
    ) -> None:
        """
        Создаёт семантические чанки документа и сохраняет их в базу 
        данных.

        На основе переданных чанков:
        - формируются действия через репозиторий,
        - выполняется вставка в полнотекстовую базу данных.

        Args:
            document_id (int): Идентификатор документа, к которому 
            относятся чанки.
            semantic_chunks (list[tuple[str, str]]): Список 
            семантических чанков в формате `(chunk_id, chunk_text)`.

        Returns:
            None

        Raises:
            DatabaseException: В случае ошибки при записи в базу данных 
            через репозиторий.
            UnexpectedException: В случае неожиданной ошибки при 
            обработке данных.

        """
        # Сохраняем чанки в репозитории
        await self._repo.create(
            user, 
            document_id, 
            semantic_chunks, 
            access_level,
        )
