from sentence_transformers import SentenceTransformer as LibSentenceTransformer


class SentenceTranformer:
    
    __slots__ = ("model")

    def __init__(self) -> None:
        self.model: LibSentenceTransformer = LibSentenceTransformer(
            "sentence-transformers/paraphrase-MiniLM-L3-v2",
        )
