from dataclasses import dataclass


@dataclass
class VectorDocument:
    id: int
    content: str
    score: float = 0.0 
