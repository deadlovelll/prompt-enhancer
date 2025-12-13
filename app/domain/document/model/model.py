from dataclasses import dataclass


@dataclass
class DocumentChunk:
    id: int | str
    document_id: int
    text: str
    
    bm25_score: float | None = None
    bm25_rank: int | None = None

    vec_distance: float | None = None
    vec_similarity: float | None = None
    vec_rank: int | None = None

    bm25_norm: float | None = None
    vec_norm: float | None = None

    fused_score: float | None = None
    ce_score: float | None = None
    final_score: float | None = None
    
    def __lt__(self, other: "DocumentChunk") -> bool:
        return (self.final_score or 0) < (other.final_score or 0)

    def __eq__(self, other: "DocumentChunk") -> bool:
        return (self.final_score or 0) == (other.final_score or 0)