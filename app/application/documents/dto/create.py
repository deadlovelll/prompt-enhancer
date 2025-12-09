from msgspec import Struct


class CreateDocumentDTO(Struct):
    file: str
