from dataclasses import dataclass

from core.constants.user import UserRole


@dataclass
class User:
    id: int
    name: str
    email: str
    access_level: int
    role: UserRole