from dataclasses import dataclass


@dataclass
class DocumentChunk:
    id: int | str
    document_id: int
    content: str
    score: float = 0.0
    total_score: float = 0.0