from dataclasses import dataclass


@dataclass
class Document:
    name: str
    content: bytes
    content_type: str