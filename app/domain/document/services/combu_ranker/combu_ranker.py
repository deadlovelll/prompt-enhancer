from domain.document.model import Document


class CombuRanker:
    
    def rank(
        self, 
        docs: list[Document], 
        bm25_norm: list[float], 
        vec_norm: list[float], 
        weight_bm25: float, 
        weight_vec: float, 
        weight_rerank: float,
    ):
        for i, d in enumerate(docs):
            d.total_score = (
                weight_bm25 * bm25_norm[i] +
                weight_vec  * vec_norm[i] +
                weight_rerank * d.vector_score 
            )
            
        sorted_bm25: list[Document] = sorted(
            docs, 
            key=lambda x: x.text_score, 
            reverse=True,
        )
        sorted_vec  = sorted(
            docs, 
            key=lambda x: x.vector_score, 
            reverse=True,
        )

        ranks_bm25: dict[int, int] = {
            d.document_id: i+1 
            for i, d in enumerate(sorted_bm25)
        }
        ranks_vec: dict[int, int]  = {
            d.document_id: i+1 
            for i, d in enumerate(sorted_vec)
        }
        
        return ranks_bm25, ranks_vec