import unittest

from clean_copy import clean_copy


class CleanCopyTests(unittest.TestCase):
    def test_codex_line_selection_removes_response_marker_and_gutter(self):
        text = "• Ready.\n\n  Copy these items:\n\n  • first item\n  • second item\n"
        self.assertEqual(clean_copy(text, app="codex"),
                         "Ready.\n\nCopy these items:\n\n• first item\n• second item\n")

    def test_codex_code_selection_keeps_code_indentation_after_the_gutter(self):
        text = "  def example():\n      return 1\n"
        self.assertEqual(clean_copy(text, app="codex"), "def example():\n    return 1\n")

    def test_codex_keeps_code_indentation_when_only_the_body_is_selected(self):
        self.assertEqual(clean_copy("      return 1\n", app="codex"), "    return 1\n")

    def test_response_marker_is_not_removed_in_an_ordinary_shell(self):
        text = "• parent\n  child\n"
        self.assertEqual(clean_copy(text, app="zsh"), text)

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
