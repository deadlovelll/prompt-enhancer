import asyncio

import deal

from domain.user.model import User
from domain.shared.exceptions import DatabaseException, UnexpectedException
from infra.db.vector.repository.document import VectorDocumentRepository
from infra.utils import NewSentenceEmbedder


class VectorCreator:
    """
    Сервис для создания векторных представлений семантических чанков
    документа и сохранения их в векторной базе данных.
    """

    # Слоты для экономии памяти
    __slots__ = ("_new_embedder", "_repo")

    def __init__(
        self,
        new_embedder: NewSentenceEmbedder,
        repo: VectorDocumentRepository,
    ) -> None:
        """
        Инициализация сервиса.

        Args:
            new_embedder (NewSentenceEmbedder): Компонент для получения
                эмбеддингов текстовых чанков.
            repo (VectorDocumentRepository): Репозиторий для работы
                с векторной базой данных.

        """
        # Репозиторий векторной базы
        self._repo: VectorDocumentRepository = repo
        self._new_embedder: NewSentenceEmbedder = new_embedder
        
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
        Создаёт векторные представления семантических чанков и
        сохраняет их в векторную базу данных.

        На основе переданных чанков:
        - формируются векторы через NewSentenceEmbedder,
        - выполняется вставка через репозиторий 
        VectorDocumentRepository.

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
        # Распаковываем текста чанков
        text_chunks: list[str] = [chunk[1] for chunk in semantic_chunks]
        # Получаем действующий луп
        loop = asyncio.get_running_loop()
        # Запускаем подсчет векторов в неблокирующем потоке
        vector_list_raw = await loop.run_in_executor(
            None,
            self._new_embedder.embed,
            text_chunks,
            True,
        )
        vector_list: list[list[float]] = vector_list_raw
        # Записываем чанк в базу данных
        await self._repo.create(
            user,
            document_id, 
            semantic_chunks, 
            vector_list,
            access_level,
        )
