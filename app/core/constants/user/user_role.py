from enum import Enum


class UserRole(Enum):
    ADMINISTRATOR = "administrator"
    MANAGER = "moderator"
    USER = "user"
