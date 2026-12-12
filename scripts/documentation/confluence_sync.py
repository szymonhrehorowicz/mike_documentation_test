"""Synchronize generated documentation with Confluence Cloud."""

import argparse
from pathlib import Path
from typing import Any

import yaml

from scripts.documentation.confluence_client import ConfluenceClient
from scripts.documentation.confluence_config import load_config
from scripts.documentation.internal_links import rewrite_internal_links


class DocumentationSyncError(Exception):
    """Raised when documentation synchronization fails."""


def load_mapping(mapping_path: Path) -> dict[str, Any]:
    """Load the Confluence page mapping."""

    if not mapping_path.exists():
        raise FileNotFoundError(f"Confluence mapping not found: {mapping_path}")

    with mapping_path.open(encoding="utf-8") as file:
        mapping = yaml.safe_load(file) or {}

    if not isinstance(mapping.get("pages"), dict):
        raise DocumentationSyncError("Mapping must contain a 'pages' dictionary.")

    return mapping


def save_mapping(
    mapping_path: Path,
    mapping: dict[str, Any],
) -> None:
    """Save the updated Confluence page mapping."""

    with mapping_path.open("w", encoding="utf-8") as file:
        yaml.safe_dump(
            mapping,
            file,
            sort_keys=False,
            allow_unicode=True,
        )


def get_storage_content(page: dict[str, Any]) -> str:
    """Extract storage-format content from a Confluence page."""

    body = page.get("body") or {}
    storage = body.get("storage") or {}

    return storage.get("value", "")


def synchronize_page(
    client: ConfluenceClient,
    space_id: str,
    page_config: dict[str, Any],
    content: str,
    dry_run: bool,
) -> str:
    """Create or update a single Confluence page."""

    title = page_config["title"]
    page_id = page_config.get("page_id")
    parent_id = page_config.get("parent_id")

    if not page_id:
        if dry_run:
            print(f"[DRY-RUN] Would create page: {title}")
            return "created"

        result = client.create_page(
            space_id=space_id,
            title=title,
            content=content,
            parent_id=parent_id,
        )

        page_config["page_id"] = str(result["id"])

        print(f"[CREATED] {title} " f"(ID: {page_config['page_id']})")

        return "created"

    page = client.get_page(str(page_id))

    current_content = get_storage_content(page)

    current_version = page.get("version", {}).get("number")

    if current_version is None:
        raise DocumentationSyncError(
            f"Page {page_id} does not contain a version number."
        )

    if current_content == content and page.get("title") == title:
        print(f"[UNCHANGED] {title}")
        return "unchanged"

    if dry_run:
        print(f"[DRY-RUN] Would update: {title} (ID: {page_id})")
        return "updated"

    client.update_page(
        page_id=str(page_id),
        title=title,
        content=content,
        version=current_version,
    )

    print(f"[UPDATED] {title} (ID: {page_id})")

    return "updated"


def synchronize_documentation(
    client: ConfluenceClient,
    space_id: str,
    space_key: str,
    source_dir: Path,
    mapping_path: Path,
    dry_run: bool = True,
) -> None:
    """Synchronize generated XHTML documentation with Confluence."""

    if not source_dir.is_dir():
        raise FileNotFoundError(f"Documentation directory not found: {source_dir}")

    mapping = load_mapping(mapping_path)
    page_mapping = mapping["pages"]

    xhtml_files = sorted(source_dir.rglob("*.xhtml"))

    if not xhtml_files:
        print("No XHTML files found.")
        return

    processed = 0
    created = 0
    updated = 0
    unchanged = 0

    for source in xhtml_files:
        relative_path = source.relative_to(source_dir).as_posix()

        if relative_path not in page_mapping:
            print(f"[SKIPPED] No mapping configured: {relative_path}")
            continue

        page_config = page_mapping[relative_path]

        if not isinstance(page_config, dict):
            raise DocumentationSyncError(
                f"Invalid mapping configuration: {relative_path}"
            )

        if not page_config.get("title"):
            raise DocumentationSyncError(f"Missing page title: {relative_path}")

        content = source.read_text(encoding="utf-8")

        content = rewrite_internal_links(
            content,
            relative_path,
            page_mapping,
            client.base_url,
            space_key,
        )

        result = synchronize_page(
            client=client,
            space_id=space_id,
            page_config=page_config,
            content=content,
            dry_run=dry_run,
        )

        if result == "created":
            created += 1
        elif result == "updated":
            updated += 1
        elif result == "unchanged":
            unchanged += 1

        processed += 1

    # Persist newly assigned page IDs after successful synchronization.
    if not dry_run:
        save_mapping(mapping_path, mapping)

    print("\nSynchronization summary")
    print("-----------------------")
    print(f"Processed:  {processed}")
    print(f"Created:    {created}")
    print(f"Updated:    {updated}")
    print(f"Unchanged:  {unchanged}")
    print(f"Dry-run:    {dry_run}")


def main() -> None:
    """Run the documentation synchronization command."""

    parser = argparse.ArgumentParser(
        description="Synchronize documentation with Confluence Cloud."
    )

    parser.add_argument(
        "--source",
        type=Path,
        default=Path("build/confluence-storage"),
        help="Directory containing generated XHTML files.",
    )

    parser.add_argument(
        "--mapping",
        type=Path,
        default=Path("config/confluence_mapping.yml"),
        help="Confluence page mapping file.",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        default=True,
        help="Preview changes without modifying Confluence (default).",
    )

    parser.add_argument(
        "--publish",
        action="store_true",
        help="Actually create or update Confluence pages.",
    )

    args = parser.parse_args()

    config = load_config()

    client = ConfluenceClient(
        base_url=config.base_url,
        email=config.email,
        api_token=config.api_token,
    )

    synchronize_documentation(
        client=client,
        space_id=config.space_id,
        space_key=config.space_key,
        source_dir=args.source,
        mapping_path=args.mapping,
        dry_run=not args.publish,
    )


if __name__ == "__main__":
    main()
