from core.constants.user import UserRole
from domain.user.model import User


class TextDeleteQuery:
    """
    Генератор запросов для удаления текстовых документов из базы.

    Создаёт параметризированный запрос для Elasticsearch или
    другой текстовой базы, учитывая права пользователя.
    
    Параметры запроса:
        - document_id (int): Идентификатор документа для удаления.
        - created_by (int, опционально): Идентификатор пользователя, 
          если пользователь не является администратором.
    """
    
    def get(
        self, 
        user: User,
        document_id: int,
    ) -> dict[str, dict[str, int]]:
        """
        Формирует запрос для удаления документа с учётом прав 
        пользователя.

        Если пользователь не имеет роли администратора, в запрос 
        добавляется проверка авторства документа (created_by = user.id).

        Args:
            user (User): Текущий пользователь, выполняющий удаление.
            document_id (int): Идентификатор документа, который нужно 
            удалить.

        Returns:
            dict[str, dict[str, int]]: Словарь с термином запроса для 
            удаления.
        """
        # Начальная структура запроса: удаляем 
        # по идентификатору документа
        base_query: dict[str, dict[str, int]] =  {
            "term": {
                "document_id": document_id,
            }
        }

        # Если пользователь не администратор, проверяем авторство
        if user.role != UserRole.ADMINISTRATOR:
            base_query["term"]["created_by"] = user.id
        
        # Возвращаем результат
        return base_query