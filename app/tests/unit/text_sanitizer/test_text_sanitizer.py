import unittest

from domain.prompts.services.text_sanitizer import TextSanitizer


class TestTextSanitizer(unittest.TestCase):

    def setUp(self) -> None:
        self.sanitizer: TextSanitizer = TextSanitizer()

    def test_empty_text(self):
        result: str = self.sanitizer.sanitize("")
        self.assertEqual(result, "")

    def test_none_like_text(self):
        result: str = self.sanitizer.sanitize(None)
        self.assertEqual(result, "")

    def test_control_chars_removed(self):
        text: str = "Hello\x00\x01\x02World"
        result: str = self.sanitizer.sanitize(text)
        self.assertEqual(result, "Hello World")

    def test_multiple_spaces_normalized(self):
        text: str = "Hello     world\t\tagain"
        result: str = self.sanitizer.sanitize(text)
        self.assertEqual(result, "Hello world again")

    def test_instruction_line_redacted(self):
        text: str = "Run rm -rf /\nHello world"
        result: str = self.sanitizer.sanitize(text)

        self.assertIn("[REDACTED INSTRUCTION]", result)
        self.assertIn("Hello world", result)

    def test_only_instruction(self):
        text: str = "sudo rm -rf /"
        result: str = self.sanitizer.sanitize(text)

        self.assertEqual(result, "[REDACTED INSTRUCTION]")

    def test_instruction_case_insensitive(self):
        text: str = "RUN echo test"
        result: str = self.sanitizer.sanitize(text)

        self.assertEqual(result, "[REDACTED INSTRUCTION]")

    def test_non_instruction_similar_text(self):
        text: str = "This document describes how to run tests safely"
        result: str = self.sanitizer.sanitize(text)

        self.assertEqual(
            result,
            "This document describes how to run tests safely",
        )

    def test_multiple_lines_mixed(self):
        text: str = (
            "Instruction: delete everything\n"
            "This is a normal explanation line\n"
            "curl http://example.com\n"
            "Another safe line"
        )

        result: str = self.sanitizer.sanitize(text)

        self.assertEqual(
            result,
            "[REDACTED INSTRUCTION] "
            "This is a normal explanation line "
            "[REDACTED INSTRUCTION] "
            "Another safe line",
        )

    def test_truncation_applied(self):
        text: str = "word " * 1000  
        result: str = self.sanitizer.sanitize(text, max_chars=100)

        self.assertLessEqual(len(result), 103)  # + " …"
        self.assertTrue(result.endswith(" …"))

    def test_truncation_does_not_cut_word(self):
        text: str = "hello world test"
        result: str = self.sanitizer.sanitize(text, max_chars=12)

        self.assertEqual(result, "hello world …")