from domain.shared.exceptions.base import DomainException


class UnexpectedException(DomainException):
    code = "unexpected_exception"
