import argparse
from pathlib import Path

from scripts.documentation.audience_parser import process_file


def build_documentation(source_dir: Path, output_dir: Path, audience: str = "user"):
    """Generate audience-specific Markdown documentation.
    Preserves the original directory structure.
    """

    if not source_dir.exists():
        raise FileNotFoundError(f"Documentation directory not found: {source_dir}")

    markdown_files = list(source_dir.rglob("*.md"))

    if not markdown_files:
        print("No Markdown files found.")
        return

    processed = 0

    for source in markdown_files:

        relative_path = source.relative_to(source_dir)

        destination = output_dir / relative_path

        process_file(source, destination, audience=audience)

        processed += 1

        print(f"Processed: {relative_path}")

    print()
    print(f"Documentation generated successfully.")
    print(f"Audience: {audience}")
    print(f"Files processed: {processed}")
    print(f"Output directory: {output_dir}")


def main():
    parser = argparse.ArgumentParser(
        description="Generate audience-specific documentation."
    )

    parser.add_argument("--source", type=Path, default=Path("docs"))
    parser.add_argument("--output", type=Path, default=Path("build/confluence"))
    parser.add_argument("--audience", choices=["user", "developer"], default="user")

    args = parser.parse_args()
    build_documentation(
        source_dir=args.source, output_dir=args.output, audience=args.audience
    )


if __name__ == "__main__":
    main()
