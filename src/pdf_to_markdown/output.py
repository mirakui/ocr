"""Markdown output handling for PDF to Markdown conversion."""

from pathlib import Path
from typing import Optional

from .models import PageResult, PageStatus


class OutputError(Exception):
    """Exception raised for output errors."""

    pass


def format_page_marker(page_index: int) -> str:
    """Format a page marker comment.

    Args:
        page_index: 0-based page index.

    Returns:
        HTML comment marking the page number (1-based).
    """
    return f"<!-- Page {page_index + 1} -->"


def format_failed_page_marker(page_index: int) -> str:
    """Format a failed page marker comment.

    Args:
        page_index: 0-based page index.

    Returns:
        HTML comment marking the failed page (1-based).
    """
    return f"<!-- Page {page_index + 1}: Conversion failed -->"


def combine_page_results(page_results: list[PageResult]) -> str:
    """Combine page results into a single markdown string.

    Args:
        page_results: List of PageResult objects.

    Returns:
        Combined markdown content with page markers.
    """
    if not page_results:
        return ""

    sections = []
    for result in page_results:
        if result.status == PageStatus.SUCCESS:
            marker = format_page_marker(result.page_index)
            sections.append(f"{marker}\n\n{result.markdown}")
        else:
            marker = format_failed_page_marker(result.page_index)
            sections.append(marker)

    return "\n\n".join(sections)


def resolve_output_path(input_path: Path, output_path: Optional[Path]) -> Path:
    """Resolve the output path for the markdown file.

    Args:
        input_path: Path to the input file or directory.
        output_path: Optional explicit output path.

    Returns:
        Resolved output path.
    """
    if output_path is not None:
        return output_path

    # Generate default path: same directory, .md extension
    if input_path.is_dir():
        return input_path.parent / f"{input_path.name}.md"
    else:
        return input_path.with_suffix(".md")


def write_markdown(content: str, output_path: Path) -> None:
    """Write markdown content to a file.

    Args:
        content: Markdown content to write.
        output_path: Path to write the file to.

    Raises:
        OutputError: If writing fails.
    """
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(content, encoding="utf-8")
    except Exception as e:
        raise OutputError(f"Failed to write output file {output_path}: {e}") from e
