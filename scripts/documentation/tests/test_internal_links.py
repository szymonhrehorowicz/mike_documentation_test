from scripts.documentation.internal_links import (
    resolve_target_path,
    rewrite_internal_links,
)

BASE_URL = "https://userdocs.atlassian.net"
SPACE_KEY = "~70121b42be267f3ba4edbba714d6d149182fa"


def test_resolve_target_path():
    result = resolve_target_path(
        source_path="installation.xhtml",
        target_path="configuration.md",
    )

    assert result == "configuration.xhtml"


def test_resolve_nested_target_path():
    result = resolve_target_path(
        source_path="guides/installation.xhtml",
        target_path="../configuration.md",
    )

    assert result == "configuration.xhtml"


def test_rewrite_internal_link():
    content = """
    <p>
        See <a href="configuration.md">configuration guide</a>.
    </p>
    """

    page_mapping = {
        "configuration.xhtml": {
            "title": "Configuration",
            "page_id": "123456",
        }
    }

    result = rewrite_internal_links(
        content=content,
        source_path="installation.xhtml",
        page_mapping=page_mapping,
        base_url=BASE_URL,
        space_key=SPACE_KEY,
    )

    assert (
        'href="https://userdocs.atlassian.net/wiki/spaces/'
        '~70121b42be267f3ba4edbba714d6d149182fa/pages/123456"' in result
    )


def test_rewrite_internal_link_with_fragment():
    content = """
    <a href="configuration.md#database">Database configuration</a>
    """

    page_mapping = {
        "configuration.xhtml": {
            "title": "Configuration",
            "page_id": "123456",
        }
    }

    result = rewrite_internal_links(
        content=content,
        source_path="installation.xhtml",
        page_mapping=page_mapping,
        base_url=BASE_URL,
        space_key=SPACE_KEY,
    )

    assert (
        'href="https://userdocs.atlassian.net/wiki/spaces/'
        '~70121b42be267f3ba4edbba714d6d149182fa/pages/123456#database"' in result
    )


def test_external_link_is_unchanged():
    content = """
    <a href="https://www.python.org">Python</a>
    """

    result = rewrite_internal_links(
        content=content,
        source_path="installation.xhtml",
        page_mapping={},
        base_url=BASE_URL,
        space_key=SPACE_KEY,
    )

    assert 'href="https://www.python.org"' in result


def test_unmapped_link_is_unchanged():
    content = """
    <a href="missing.md">Missing documentation</a>
    """

    result = rewrite_internal_links(
        content=content,
        source_path="installation.xhtml",
        page_mapping={},
        base_url=BASE_URL,
        space_key=SPACE_KEY,
    )

    assert 'href="missing.md"' in result


def test_link_without_page_id_is_unchanged():
    content = """
    <a href="configuration.md">Configuration</a>
    """

    page_mapping = {
        "configuration.xhtml": {
            "title": "Configuration",
            "page_id": None,
        }
    }

    result = rewrite_internal_links(
        content=content,
        source_path="installation.xhtml",
        page_mapping=page_mapping,
        base_url=BASE_URL,
        space_key=SPACE_KEY,
    )

    assert 'href="configuration.md"' in result
