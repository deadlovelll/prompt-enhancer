from pgvector.psycopg import Vector

from domain.user.model import User


class TupleCreator:
    """
    Сервис для преобразования семантических чанков и их эмбеддингов
    в кортежи, пригодные для массовой вставки в базу данных.

    Объединяет идентификатор чанка, текст, эмбеддинг и идентификатор 
    документа в единый формат.
    """

    def create(
        self,
        user: User,
        semantic_chunks: list[tuple[str, str]],
        embeddings: list[list[float]],
        document_id: int,
        access_level: int,
    ) -> list[tuple[str, str, Vector, int, int, int]]:
        """
        Преобразует список семантических чанков и эмбеддингов
        в формат для вставки в базу.

        Args:
            semantic_chunks (list[tuple[str, str]]): Список чанков в 
            формате `(chunk_id, chunk_text)`.
            embeddings (list[list[float]]): Список векторных 
            представлений для каждого чанка.
            document_id (int): Идентификатор документа, к которому 
            относятся чанки.

        Returns:
            list[tuple[str, str, Vector, int, int, int]]: Список кортежей в
            формате `(chunk_id, text, embedding_str, document_id, 
            user_id, access_level)`, где `embedding_str` — это строковое
            представление вектора.

        """
        # Преобразуем каждый чанк и его эмбеддинг в кортеж для вставки
        result: list[tuple[str, str, Vector, int, int, int]] = [
            (
                # Идентификатор чанка
                chunk_id,
                # Текст чанка
                content,
                # Эмбеддинг в виде вектора
                Vector(emb),
                # Идентификатор документа
                document_id,
                # Идентификатор пользователя
                user.id,
                # Уровень доступа документа
                access_level,
            )
            for (chunk_id, content), emb in zip(semantic_chunks, embeddings)
        ]

        # Возвращаем сформированные кортежи
        return result
