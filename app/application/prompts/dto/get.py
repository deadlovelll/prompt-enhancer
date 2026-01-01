from msgspec import Struct


class GetDocumentDTO(Struct):
    text: str
