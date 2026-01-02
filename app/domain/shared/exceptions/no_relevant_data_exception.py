from domain.shared.exceptions.base import DomainException


class NoRelevantDataException(DomainException):
    code = "no_relevant_data_exception"
