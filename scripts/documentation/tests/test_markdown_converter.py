from scripts.documentation.markdown_converter import (
    markdown_to_confluence_storage,
)


def test_headings_and_paragraphs():
    markdown = """
# Installation

This is an installation guide.

## Prerequisites

Python is required.
"""

    result = markdown_to_confluence_storage(markdown)
    assert "<h1>Installation</h1>" in result
    assert "<h2>Prerequisites</h2>" in result
    assert "<p>This is an installation guide.</p>" in result


def test_lists():
    markdown = """
- First
- Second
- Third
"""

    result = markdown_to_confluence_storage(markdown)
    assert "<ul>" in result
    assert "<li>First</li>" in result
    assert "<li>Second</li>" in result
    assert "<li>Third</li>" in result


def test_tables():
    markdown = """
| Name | Version |
|---|---|
| Python | 3.14 |
| MkDocs | 1.6 |
"""

    result = markdown_to_confluence_storage(markdown)
    assert "<table>" in result
    assert "<th>Name</th>" in result
    assert "<th>Version</th>" in result
    assert "<td>Python</td>" in result
    assert "<td>3.14</td>" in result


def test_code_blocks():
    markdown = """
```python
print("Hello World")
```
"""
    result = markdown_to_confluence_storage(markdown)
    assert "<pre>" in result
    assert "print(&quot;Hello World&quot;)" in result


def test_links():
    markdown = """ [Python](https://www.python.org) """
    result = markdown_to_confluence_storage(markdown)
    assert '<a href="https://www.python.org">' in result
    assert "Python</a>" in result


def test_bold_and_italic():
    markdown = """ **Bold text**
    *Italic text*"""
    result = markdown_to_confluence_storage(markdown)
    assert "<strong>Bold text</strong>" in result
    assert "<em>Italic text</em>" in result
