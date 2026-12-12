import re
from pathlib import Path

START_MARKER = re.compile(r"<!--\s*audience:\s*(user|developer|both)\s*-->")
END_MARKER = "<!-- /audience -->"


class AudienceParserError(Exception):
    pass


def extract_audience_content(markdown: str, audience: str = "user"):
    """
    Extract Markdown content intended for particular audience.

    Unmarked content is considered developer-only.
    """

    if audience not in ("user", "developer"):
        raise ValueError(f"Unsupported audience: {audience}")

    output = []
    stack = []

    # Unmarked content is developer-only.
    current_visibility = audience == "developer"

    for line in markdown.splitlines():

        start = START_MARKER.fullmatch(line.strip())

        if start:
            section_audience = start.group(1)

            # Remember the parent visibility.
            stack.append(current_visibility)

            # Explicitly marked sections determine their visibility.
            current_visibility = (
                section_audience in ("user", "both") if audience == "user" else True
            )

            # A nested section cannot override its parent's visibility.
            if len(stack) > 1:
                current_visibility = stack[-1] and current_visibility

            continue

        if line.strip() == END_MARKER:

            if not stack:
                raise AudienceParserError("Unexpected audience closing marker")

            current_visibility = stack.pop()
            continue

        if current_visibility:
            output.append(line)

    if stack:
        raise AudienceParserError("Unclosed audience marker")

    return "\n".join(output)


def process_file(source: Path, destination: Path, audience: str = "user"):
    """Process a Markdown file for a specific audience."""
    markdown = source.read_text(encoding="utf-8")
    filtered = extract_audience_content(markdown, audience=audience)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(filtered, encoding="utf-8")
