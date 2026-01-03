from typing import TypeAlias

from core.constants.user import UserRole
from domain.user.model import User

DeleteQuery: TypeAlias = (
    dict[str, dict[str, int]] 
    | dict[str, dict[str, list[dict[str, dict[str, int]]]]]
)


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
    ) -> DeleteQuery:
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
        if user.role == UserRole.ADMINISTRATOR:
            # Админ может удалить любой документ
            return {
                "term": {
                    "document_id": document_id
                }
            }

        # Обычный пользователь: проверяем авторство
        return {
            "bool": {
                "must": [
                    {"term": {"document_id": document_id}},
                    {"term": {"created_by": user.id}}
                ]
            }
        }
