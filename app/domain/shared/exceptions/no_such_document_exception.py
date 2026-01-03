from domain.shared.exceptions.base import DomainException


class NoSuchDocumentException(DomainException):
    code = "no_such_document_exception"
