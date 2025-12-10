from dataclasses import dataclass


@dataclass
class Document:
    id: int
    document_id: int
    content: str
    text_score: float = 0.0
    vector_score: float = 0.0
    total_score: float = 0.0
