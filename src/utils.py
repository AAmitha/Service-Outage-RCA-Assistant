from __future__ import annotations

import sys
import textwrap


def collect_multiline_input(prompt: str, terminator: str = "END") -> str:
    """Collect multi-line input from stdin until the terminator token is entered."""
    print(prompt)
    print(f"(Finish input by typing '{terminator}' on a new line)")

    lines: list[str] = []
    while True:
        try:
            line = input()
        except EOFError:
            break

        if line.strip() == terminator:
            break
        lines.append(line)
    return "\n".join(lines).strip()


def clean_logs(raw_text: str) -> str:
    """Normalize whitespace, drop empty lines, and truncate excessive gaps."""
    if not raw_text:
        return ""

    cleaned_lines: list[str] = []
    for line in raw_text.splitlines():
        stripped = line.rstrip()
        if not stripped:
            if cleaned_lines and cleaned_lines[-1] != "":
                cleaned_lines.append("")
            continue
        cleaned_lines.append(stripped)

    return "\n".join(cleaned_lines).strip()


def print_banner(message: str) -> None:
    """Render a lightweight banner for CLI clarity."""
    width = min(80, max(40, len(message) + 8))
    divider = "-" * width
    print(divider)
    print(message.center(width))
    print(divider)


def wrap_markdown(text: str, width: int = 90) -> str:
    """Wrap Markdown text for console readability."""
    paragraphs = text.split("\n")
    wrapped = [
        textwrap.fill(p, width=width) if p and not p.startswith("- ") else p
        for p in paragraphs
    ]
    return "\n".join(wrapped)

