from pathlib import Path
from unittest.mock import MagicMock

import yaml

from scripts.documentation.confluence_sync import (
    get_storage_content,
    load_mapping,
    synchronize_documentation,
    synchronize_page,
)


def test_get_storage_content():
    page = {
        "body": {
            "storage": {
                "value": "<h1>Installation</h1>",
            }
        }
    }

    assert get_storage_content(page) == "<h1>Installation</h1>"


def test_get_storage_content_without_body():
    assert get_storage_content({}) == ""


def test_load_mapping(tmp_path: Path):
    mapping_path = tmp_path / "mapping.yml"

    mapping_path.write_text(
        """
pages:
  installation.xhtml:
    title: Installation Guide
    page_id: "123456"
        """,
        encoding="utf-8",
    )

    mapping = load_mapping(mapping_path)

    assert "installation.xhtml" in mapping["pages"]
    assert mapping["pages"]["installation.xhtml"]["page_id"] == "123456"


def test_create_page_dry_run():
    client = MagicMock()

    page_config = {
        "title": "Installation Guide",
        "page_id": None,
        "parent_id": None,
    }

    result = synchronize_page(
        client=client,
        space_id="123",
        page_config=page_config,
        content="<h1>Installation</h1>",
        dry_run=True,
    )

    assert result == "created"
    client.create_page.assert_not_called()


def test_create_page():
    client = MagicMock()

    client.create_page.return_value = {
        "id": "987654",
    }

    page_config = {
        "title": "Installation Guide",
        "page_id": None,
        "parent_id": None,
    }

    result = synchronize_page(
        client=client,
        space_id="123",
        page_config=page_config,
        content="<h1>Installation</h1>",
        dry_run=False,
    )

    assert result == "created"
    assert page_config["page_id"] == "987654"
    client.create_page.assert_called_once()


def test_unchanged_page():
    client = MagicMock()

    client.get_page.return_value = {
        "title": "Installation Guide",
        "version": {
            "number": 1,
        },
        "body": {
            "storage": {
                "value": "<h1>Installation</h1>",
            }
        },
    }

    page_config = {
        "title": "Installation Guide",
        "page_id": "123456",
        "parent_id": None,
    }

    result = synchronize_page(
        client=client,
        space_id="123",
        page_config=page_config,
        content="<h1>Installation</h1>",
        dry_run=False,
    )

    assert result == "unchanged"
    client.update_page.assert_not_called()


def test_update_page():
    client = MagicMock()

    client.get_page.return_value = {
        "title": "Installation Guide",
        "version": {
            "number": 3,
        },
        "body": {
            "storage": {
                "value": "<h1>Old content</h1>",
            }
        },
    }

    page_config = {
        "title": "Installation Guide",
        "page_id": "123456",
        "parent_id": None,
    }

    result = synchronize_page(
        client=client,
        space_id="123",
        page_config=page_config,
        content="<h1>New content</h1>",
        dry_run=False,
    )

    assert result == "updated"

    client.update_page.assert_called_once_with(
        page_id="123456",
        title="Installation Guide",
        content="<h1>New content</h1>",
        version=3,
    )


def test_documentation_mapping_is_updated(tmp_path: Path):
    source_dir = tmp_path / "confluence-storage"
    source_dir.mkdir()

    mapping_path = tmp_path / "mapping.yml"

    mapping_path.write_text(
        """
pages:
  installation.xhtml:
    title: Installation Guide
    page_id: null
    parent_id: null
        """,
        encoding="utf-8",
    )

    (source_dir / "installation.xhtml").write_text(
        "<h1>Installation</h1>",
        encoding="utf-8",
    )

    client = MagicMock()
    client.create_page.return_value = {"id": "987654"}

    synchronize_documentation(
        client=client,
        space_id="123",
        space_key="321",
        source_dir=source_dir,
        mapping_path=mapping_path,
        dry_run=False,
    )

    mapping = yaml.safe_load(mapping_path.read_text(encoding="utf-8"))

    assert mapping["pages"]["installation.xhtml"]["page_id"] == "987654"
