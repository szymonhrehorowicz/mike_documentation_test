import argparse
from pathlib import Path
from scripts.documentation.markdown_converter import convert_file


def convert_documentation(source_dir: Path, output_dir: Path):
    """
    Convert all generated Markdown files into Confluence-compatible XHTML
    """

    if not source_dir.exists():
        raise FileNotFoundError(
            f"Source directory not found: {source_dir}",
        )

    markdown_files = list(source_dir.rglob("*.md"))

    if not markdown_files:
        print("No Markdown files found.")
        return

    processed = 0

    for source in markdown_files:
        relative_path = source.relative_to(source_dir)
        destination = (output_dir / relative_path).with_suffix(".xhtml")
        convert_file(source, destination)
        processed += 1
        print(f"Converted: {relative_path}")

    print()
    print("Conversion completed.")
    print(f"Files converted: {processed}")
    print(f"Output directory: {output_dir}")


def main():
    parser = argparse.ArgumentParser(
        description="Convert Markdown documentation to Confluence XHTML."
    )

    parser.add_argument("--source", type=Path, default=Path("build/confluence"))
    parser.add_argument("--output", type=Path, default=Path("build/confluence-storage"))

    args = parser.parse_args()

    convert_documentation(
        source_dir=args.source,
        output_dir=args.output,
    )


if __name__ == "__main__":
    main()
