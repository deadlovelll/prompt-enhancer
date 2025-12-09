import unittest

from infra.utils.tokenizer import TextTokenizer

class TestTokenizer(unittest.TestCase):
    
    def setUp(self) -> None:
        self.tokenizer: TextTokenizer = TextTokenizer()
        return super().setUp()
    
    def test_tokenize_text(self) -> None:
        """Проверяем что текст корректно токенизируется"""
        text: str = "Привет, как дела?"
        result: list[str] = self.tokenizer.tokenize(text)
        self.assertEqual(result, ["Привет", "как", "дела"])
        
    def test_tokenize_glue_text(self) -> None:
        """Проверяем что слипшийся текст будет слипшимся"""
        text: str = "ПриветКакДела"
        result: list[str] = self.tokenizer.tokenize(text)
        self.assertEqual(result, ["ПриветКакДела"])
        
    def test_tokenize_empty_list_on_point(self) -> None:
        """Проверяем что точки не попадут в результат"""
        text: str = "..............................."
        result: list[str] = self.tokenizer.tokenize(text)
        self.assertEqual(result, [])
        
    def test_tokenize_empty_list_on_comma(self) -> None:
        """Проверяем что запятые не попадут в результат"""
        text: str = ",,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,"
        result: list[str] = self.tokenizer.tokenize(text)
        self.assertEqual(result, [])