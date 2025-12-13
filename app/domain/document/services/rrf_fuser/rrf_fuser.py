from domain.document.model import DocumentChunk


class RRFFuser:

    def fuse(self, chunks: list[DocumentChunk]) -> None:
        K: int = 60
        for c in chunks:
            score = 0.0
            if c.bm25_rank:
                score += 1 / (K + c.bm25_rank)
            if c.vec_rank:
                score += 1 / (K + c.vec_rank)
            c.fused_score = score
