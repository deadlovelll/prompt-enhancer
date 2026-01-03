from domain.shared.exceptions.base import DomainException


class NotAuthenticatedException(DomainException):
    code = "no_relevant_data_exception"
