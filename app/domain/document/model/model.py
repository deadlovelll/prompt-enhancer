from dataclasses import dataclass


@dataclass
class Document:
    id: int
    name: str
    content: bytes
    content_type: str
