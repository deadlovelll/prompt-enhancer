from domain.document.model import DocumentChunk


class FinalScoreCalculator:
    
    def calculate(
        self,
        chunks: list[DocumentChunk],
        w_ce=0.7,
        w_fused=0.2,
        w_bm25=0.1,
    ) -> None:
        
        for c in chunks:
            c.final_score = (
                w_ce * (c.ce_score or 0.0)
                + w_fused * (c.fused_score or 0.0)
                + w_bm25 * (c.bm25_norm or 0.0)
            )