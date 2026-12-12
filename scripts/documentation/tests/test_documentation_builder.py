from pathlib import Path

from scripts.documentation.documentation_builder import build_documentation


def test_build_documentation(tmp_path):
    source = tmp_path / "docs"
    output = tmp_path / "build" / "confluence"

    source.mkdir()

    (source / "installation.md").write_text(
        """
        
    Installation

    <!-- audience: user -->

    User installation instructions.

    <!-- /audience -->

    <!-- audience: developer -->

    Internal implementation details.

    <!-- /audience -->

    """,
        encoding="utf-8",
    )

    nested = source / "users"
    nested.mkdir()

    (nested / "getting-started.md").write_text(
        """

    Getting Started

    <!-- audience: user -->

    Welcome!

    <!-- /audience -->

    """,
        encoding="utf-8",
    )

    build_documentation(source_dir=source, output_dir=output, audience="user")

    installation = (output / "installation.md").read_text(encoding="utf-8")

    getting_started = (output / "users" / "getting-started.md").read_text(
        encoding="utf-8"
    )

    assert "User installation instructions" in installation
    assert "Internal implementation details" not in installation

    assert "Welcome!" in getting_started

    assert (output / "users" / "getting-started.md").exists()


def test_missing_source_directory(tmp_path):

    source = tmp_path / "missing"
    output = tmp_path / "build"

    try:
        build_documentation(source, output)
        assert False, "Expected FileNotFoundError"
    except FileNotFoundError:
        pass
