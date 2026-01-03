from domain.shared.exceptions.base import DomainException


class NotPermittedException(DomainException):
    code = "not_permitted_exception"
