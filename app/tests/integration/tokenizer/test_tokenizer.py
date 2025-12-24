import unittest
from infra.utils.tokenizer import Tokenizer 


class TestTokenizerIntegration(unittest.TestCase):

    def test_tokenizer_loads_and_tokenizes(self):
        tokenizer: Tokenizer = Tokenizer()
        self.assertIsNotNone(tokenizer.model, "Токенизатор не загрузился")

        text: str = "Hello world!"
        tokens: list[float] = tokenizer.model(text)

        self.assertIn("input_ids", tokens)
        self.assertTrue(
            len(tokens["input_ids"]) > 0, 
            "Токенизация вернула пустой результат",
        )