import unittest

from domain.shared.services import SentenceTokenizer


class TestSentenceTokenizer(unittest.TestCase):

    def setUp(self):
        self.tokenizer = SentenceTokenizer()

    def test_single_sentence_with_dot(self):
        text = "Hello world."
        result = self.tokenizer.tokenize(text)
        self.assertEqual(result, ["Hello world."])

    def test_multiple_sentences(self):
        text = "Hello world. How are you? I'm fine!"
        result = self.tokenizer.tokenize(text)
        self.assertEqual(
            result,
            ["Hello world.", "How are you?", "I'm fine!"],
        )

    def test_multiple_punctuation(self):
        text = "What?! Are you serious!!! Yes."
        result = self.tokenizer.tokenize(text)
        self.assertEqual(
            result,
            ["What?!", "Are you serious!!!", "Yes."],
        )

    def test_no_space_after_punctuation(self):
        text = "Hello world.How are you?"
        result = self.tokenizer.tokenize(text)

        # ВАЖНО:
        # Текущая реализация НЕ разделит предложения без пробела.
        # Это фиксируем тестом, чтобы поведение было явным.
        self.assertEqual(
            result,
            ["Hello world.How are you?"],
        )

    def test_trailing_text_without_punctuation(self):
        text = "Hello world. This is last sentence"
        result = self.tokenizer.tokenize(text)
        self.assertEqual(
            result,
            ["Hello world.", "This is last sentence"],
        )

    def test_only_whitespace(self):
        text = "   "
        result = self.tokenizer.tokenize(text)
        self.assertEqual(result, [""])

    def test_empty_string(self):
        text = ""
        result = self.tokenizer.tokenize(text)
        self.assertEqual(result, [""])

    def test_newlines_as_whitespace(self):
        text = "Hello world.\nHow are you?\nI'm fine."
        result = self.tokenizer.tokenize(text)
        self.assertEqual(
            result,
            ["Hello world.", "How are you?", "I'm fine."],
        )
