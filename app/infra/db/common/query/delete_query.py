from core.constants.user import UserRole
from domain.user.model import User


class DeleteDocumentHistoryQuery:
    """
    Генератор SQL-запроса для удаления всех записей, связанных с 
    документом.

    Метод `get` возвращает готовую строку запроса DELETE, 
    в которой используется параметризированное значение `document_id`.
    Это позволяет безопасно удалять все записи, относящиеся к 
    конкретному документу, без риска SQL-инъекции.
    """

    def get(self, user: User, params: list[int | str]) -> str:
        """
        Возвращает SQL-запрос для удаления всех записей по document_id.

        Returns:
            user (User): Текущий пользователь, выполняющий операцию.
            params: (list[int]): Список параметров для передачи в 
            запрос.

        """
        # Инициализируем базовый запрос к базе данных
        base_sql: str = "DELETE FROM document_history WHERE document_id = %s"
        # Если роль юзера не администратор -
        # добавляем условие на проверку авторства документа
        if user.role != UserRole.ADMINISTRATOR:
            params.append(user.id)
            base_sql += " AND created_by = %s"
        # Добавляем RETURNING для проверки
        # существования документа
        base_sql += " RETURNING id"
        # Возвращаем результат
        return base_sql
