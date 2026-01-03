from dataclasses import dataclass

from core.constants.user import UserRole


@dataclass
class User:
    """
    Доменная модель пользователя.

    Атрибуты:
        id (int): Уникальный идентификатор пользователя.
        name (str): Полное имя пользователя.
        email (str): Электронная почта пользователя.
        access_level (int): Уровень доступа пользователя в системе.
        role (UserRole): Роль пользователя (например, администратор, 
        менеджер, обычный пользователь).
    """

    id: int
    name: str
    email: str
    access_level: int
    role: UserRole
