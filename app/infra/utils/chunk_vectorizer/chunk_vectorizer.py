import numpy as np

from infra.utils.sentence_transformer import SentenceTranformer


class ChunkVectorizer:

    __slots__ = ("_sentence_transformer")

    def __init__(
        self,
        sentence_transformer: SentenceTranformer,
    ) -> None:

        self._sentence_transformer: SentenceTranformer = sentence_transformer

    def vectorize(
        self, 
        chunks: list[str]
    ) -> list[list[float]]:
        
        chunk_embeddings: np.ndarray = self._sentence_transformer.model.encode(
            chunks,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )
        return chunk_embeddings.tolist()
