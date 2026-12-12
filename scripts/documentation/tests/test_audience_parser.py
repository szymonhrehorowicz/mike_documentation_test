from scripts.documentation.audience_parser import extract_audience_content


def test_user_content():

    markdown = """
# Installation

<!-- audience: user -->

User instructions.

<!-- /audience -->

<!-- audience: developer -->

Internal implementation.

<!-- /audience -->
"""

    result = extract_audience_content(markdown, "user")

    assert "User instructions" in result
    assert "Internal implementation" not in result


def test_developer_content():

    markdown = """
# Installation

<!-- audience: user -->

User instructions.

<!-- /audience -->

<!-- audience: developer -->

Internal implementation.

<!-- /audience -->
"""

    result = extract_audience_content(markdown, "developer")

    assert "User instructions" in result
    assert "Internal implementation" in result


def test_unmarked_content():

    markdown = """
# Installation

Unmarked developer documentation.
"""

    result = extract_audience_content(markdown, "user")

    assert "Unmarked developer documentation" not in result
