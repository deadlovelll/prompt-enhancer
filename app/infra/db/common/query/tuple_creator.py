from domain.user.model import User


class DocumentHistoryTupleCreator:
    """
    Модуль формирования кортежей с метаданными документа
    для вставки в векторную базу данных.

    Используется для подготовки информации о документе:
    его идентификатора, имени и данных пользователя,
    загрузившего документ.
    """

    def create(
        self,
        user: User,
        document_id: int,
        document_name: str,
        access_level: int,
    ) -> list[tuple[int, str, str, str]]:
        """
        Формирует кортеж с метаданными документа.

        Кортеж содержит:
        - идентификатор документа,
        - имя документа,
        - идентификатор пользователя,
        - имя пользователя.

        Args:
            user (User): Пользователь, загрузивший документ.
            document_id (int): Идентификатор документа.
            document_name (str): Название документа.

        Returns:
            list[tuple[int, str, int, str]]:
                Список с одним кортежем в формате
                `(document_id, document_name, created_by, 
                created_by_name)`.
        """
        # Преобразуем информацию о файле в кортеж для записи
        result: list[tuple[int, str, str, str]] = [
            (
                # Идентификатор документа
                document_id,
                # Название документа
                document_name,
                # Идентификатор пользователя
                user.id,
                # Имя пользователя, загрузившего документ
                user.name,
                # Уровень доступа документа
                access_level,
            )
        ]

        # Возвращаем сформированные кортежи
        return result
