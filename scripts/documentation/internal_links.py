"""Resolve internal documentation links to Confluence page URLs."""

from pathlib import PurePosixPath
from urllib.parse import unquote, urlsplit
import posixpath
from bs4 import BeautifulSoup


def resolve_target_path(
    source_path: str,
    target_path: str,
) -> str:
    """Resolve a relative Markdown link against its source document."""

    source = PurePosixPath(source_path)
    target = PurePosixPath(unquote(target_path))

    resolved = posixpath.normpath(str(source.parent / target))

    resolved_path = PurePosixPath(resolved)

    if resolved_path.suffix.lower() in (".md", ".markdown"):
        resolved_path = resolved_path.with_suffix(".xhtml")

    return resolved_path.as_posix()


def rewrite_internal_links(
    content: str,
    source_path: str,
    page_mapping: dict,
    base_url: str,
    space_key: str,
) -> str:
    """Replace relative Markdown links with Confluence page URLs.

    Args:
        content: XHTML content to process.
        source_path: Relative path of the source XHTML document.
        page_mapping: Confluence page mapping.
        base_url: Confluence instance URL.

    Returns:
        XHTML content with resolved internal links.
    """
    soup = BeautifulSoup(content, "html.parser")

    for anchor in soup.find_all("a", href=True):
        href = anchor["href"]
        parsed_url = urlsplit(href)

        # Ignore external links and non-page references.
        if parsed_url.scheme or parsed_url.netloc:
            continue

        if not parsed_url.path:
            continue

        # Ignore links that are not Markdown document references.
        if PurePosixPath(parsed_url.path).suffix.lower() not in (
            ".md",
            ".markdown",
        ):
            continue

        target_path = resolve_target_path(
            source_path=source_path,
            target_path=parsed_url.path,
        )

        target_page = page_mapping.get(target_path)

        if not target_page:
            print(
                f"[WARNING] No Confluence mapping found " f"for internal link: {href}"
            )
            continue

        page_id = target_page.get("page_id")

        if not page_id:
            print(
                f"[WARNING] No Confluence page ID available "
                f"for internal link: {href}"
            )
            continue

        confluence_url = (
            f"{base_url.rstrip('/')}/wiki/spaces/" f"{space_key}/pages/{page_id}"
        )

        anchor["href"] = (
            f"{confluence_url}"
            f"{parsed_url.query and '?' + parsed_url.query or ''}"
            f"{parsed_url.fragment and '#' + parsed_url.fragment or ''}"
        )

    return str(soup)
