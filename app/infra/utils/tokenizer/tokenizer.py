from transformers import AutoTokenizer


class Tokenizer:
    
    def __init__(self) -> None:
        self.model = AutoTokenizer.from_pretrained(
            "sentence-transformers/all-MiniLM-L6-v2"
        )