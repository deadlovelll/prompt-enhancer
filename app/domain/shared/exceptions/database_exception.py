from domain.shared.exceptions.base import DomainException


class DatabaseException(DomainException):
    code = "database_exception"
