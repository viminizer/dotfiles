import unittest

from clean_copy import clean_copy


class CleanCopyTests(unittest.TestCase):
    def test_removes_terminal_margin_and_keeps_paragraphs(self):
        text = "  Copy these items:   \n\n  • first item  \n  • second item\n"
        self.assertEqual(clean_copy(text), "Copy these items:\n\n• first item\n• second item\n")

    def test_preserves_relative_code_indentation_and_list_nesting(self):
        text = "  def example():\n      return 1\n\n  - parent\n    - child\n"
        self.assertEqual(clean_copy(text), "def example():\n    return 1\n\n- parent\n  - child\n")

    def test_preserves_newlines_and_unindented_text(self):
        self.assertEqual(clean_copy("first\nsecond"), "first\nsecond")
        self.assertEqual(clean_copy("first\nsecond\n"), "first\nsecond\n")

    def test_empty_input_and_blank_lines(self):
        self.assertEqual(clean_copy(""), "")
        self.assertEqual(clean_copy("  \n \n"), "\n\n")


if __name__ == "__main__":
    unittest.main()
