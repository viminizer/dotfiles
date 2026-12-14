#!/usr/bin/env python3
"""Remove terminal padding without changing relative indentation or paragraphs."""
import sys
import textwrap
import argparse


def clean_copy(text, app=""):
    lines = [line.rstrip(" \t") for line in text.split("\n")]
    if app == "codex":
        # Codex draws a response marker in the same two columns as its margin.
        # Strip that fixed gutter, not code indentation or body list markers.
        return "\n".join(line[2:] if line.startswith(("• ", "  ")) else line
                         for line in lines)
    return textwrap.dedent("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--app", default="", help="Foreground pane command")
    args = parser.parse_args()
    try:
        sys.stdout.write(clean_copy(sys.stdin.read(), app=args.app))
    except (OSError, UnicodeError) as error:
        print(f"Clean copy failed: {error}", file=sys.stderr)
        sys.exit(1)
