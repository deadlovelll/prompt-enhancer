from dataclasses import dataclass


@dataclass 
class TextDocument:
    id: int
    content: str
    relevance_score: float