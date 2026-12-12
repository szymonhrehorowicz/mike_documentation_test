from pathlib import Path
import markdown


def markdown_to_confluence_storage(content: str) -> str:
    """
    Convert Markdown into XHTML compatible with Confluence Cloud storage representation
    """
    return markdown.markdown(
        content,
        extensions=[
            "tables",
            "fenced_code",
            "sane_lists",
        ],
        output_format="xhtml",
    )


def convert_file(source: Path, destination: Path):
    """
    Convert a Markdown file into Confluence storage XHTML.
    """
    content = source.read_text(encoding="utf-8")
    storage_content = markdown_to_confluence_storage(content)
    destination.parent.mkdir(
        parents=True,
        exist_ok=True,
    )
    destination.write_text(
        storage_content,
        encoding="utf-8",
    )
