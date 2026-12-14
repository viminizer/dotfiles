#!/usr/bin/env python3
"""Remove terminal padding without changing relative indentation or paragraphs."""
import sys
import textwrap


def clean_copy(text):
    lines = [line.rstrip(" \t") for line in text.split("\n")]
    return textwrap.dedent("\n".join(lines))


if __name__ == "__main__":
    try:
        sys.stdout.write(clean_copy(sys.stdin.read()))
    except (OSError, UnicodeError) as error:
        print(f"Clean copy failed: {error}", file=sys.stderr)
        sys.exit(1)
