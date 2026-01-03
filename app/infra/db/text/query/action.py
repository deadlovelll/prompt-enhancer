from domain.user.model import User


class ActionCreator:
    """
    Сервис для формирования действий (actions) для массовой индексации
    документов в Elasticsearch.

    Создаёт список словарей, которые затем передаются в bulk-вставку.
    """

    def create(
        self,
        user: User,
        document_id: int,
        semantic_chunks: list[tuple[str, str]],
        index: str,
        access_level: int,
    ) -> list[dict[str, str | dict[str, int | str]]]:
        """
        Формирует список действий для bulk-вставки семантических чанков.

        Для каждого чанка создаётся словарь с операцией индексирования,
        указанием индекса, идентификатора документа и содержимого.

        Args:
            document_id (int): Идентификатор документа, к которому 
            относятся чанки.
            semantic_chunks (list[tuple[str, str]]): Список 
            семантических чанков в формате `(chunk_id, chunk_text)`.

        Returns:
            list[dict[str, str | dict[str, int | str]]]: Список действий
            для bulk-вставки.

        """
        # Создаём actions для bulk-вставки
        actions: list[dict[str, str | dict[str, int | str]]] = [
            {
                # Тип операции — индексирование
                "_op_type": "index",
                # Название индекса
                "_index": index,
                # Идентификатор документа
                "_id": chunk_id,
                # Содержимое документа
                "_source": {
                    # Идентификатор пользователя,
                    # создавшего документ в системе
                    "created_by": user.id,
                    # Идентификатор документа
                    "document_id": document_id,
                    # Содержание чанка
                    "text": content,
                    # Уровень доступа документа
                    "access_level": access_level,
                },
            }
            for chunk_id, content in semantic_chunks
        ]

        return actions
