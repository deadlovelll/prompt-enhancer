from msgspec import Struct


class GetDocumentDTO(Struct):
    content: str
