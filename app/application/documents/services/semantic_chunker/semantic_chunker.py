import uuid

import numpy as np

from infra.utils import SentenceChunker, SentenceEmbedder, SentenceSegmenter


class SemanticChunker:
    
    __slots__ = ('_chunker', '_embedder', '_segmenter')
    
    def __init__(
        self,
        chunker: SentenceChunker,
        embedder: SentenceEmbedder,
        segmenter: SentenceSegmenter,
    ) -> None:
        
        self._chunker: SentenceChunker = chunker
        self._embedder: SentenceEmbedder = embedder
        self._segmenter: SentenceSegmenter = segmenter
        
    def chunk(self, sentences: list[str]) -> list[tuple[str, str]]:
        embeddings: np.ndarray = self._embedder.embed(sentences)
        similaraities: np.ndarray = self._chunker.chunk(embeddings)
        semantic_chunks: list[tuple[str, str]] = [
            (str(uuid.uuid4()), chunk)
            for chunk in self._segmenter.segment(
                sentences,
                similaraities,
            )
        ]
        return semantic_chunks