from core.constants.user import UserRole
from domain.user.model import User


class ListDocumentHistoryQuery:
    """
    Генератор SQL-запросов для получения истории документов.

    Формирует запрос к таблице `document_history` с учётом роли
    пользователя:
    - администратор получает все записи;
    - остальные пользователи — только свои.
    """

    def get(self, user: User, params: list[str]) -> str:
        """
        Возвращает SQL-запрос для получения истории документов.

        Args:
            user (User): Пользователь, для которого формируется запрос.

        Returns:
            str: SQL-запрос к таблице `document_history`.
        """
        if user.role == UserRole.ADMINISTRATOR:
            return "SELECT * FROM document_history"
        params.append(user.id)
        return "SELECT * FROM document_history WHERE created_by = %s"
