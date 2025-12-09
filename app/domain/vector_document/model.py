from dataclasses import dataclass


@dataclass
class VectorDocument:
    id: int
    content: str
