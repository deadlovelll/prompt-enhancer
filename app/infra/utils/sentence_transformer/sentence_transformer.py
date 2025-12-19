from sentence_transformers import SentenceTransformer as LibSentenceTransformer


class SentenceTranformer:

    def __init__(self) -> None:
        self.model: LibSentenceTransformer

    def init_model(self) -> None:
        self.model: LibSentenceTransformer = LibSentenceTransformer(
            "sentence-transformers/paraphrase-MiniLM-L3-v2",
        )
