from domain.shared.exceptions.base import DomainException


class EmptyDocumentException(DomainException):
    code = "empty_document_exception"
