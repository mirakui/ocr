"""Unit tests for markdown output handler."""

from pathlib import Path

import pytest

from pdf_to_markdown.models import PageResult, PageStatus
from pdf_to_markdown.output import (
    OutputError,
    format_page_marker,
    format_failed_page_marker,
    combine_page_results,
    write_markdown,
    resolve_output_path,
)


class TestFormatPageMarker:
    """Tests for page marker formatting."""

    def test_formats_page_marker(self):
        """Should format page marker with correct number."""
        result = format_page_marker(0)
        assert result == "<!-- Page 1 -->"

    def test_formats_page_marker_double_digit(self):
        """Should format page marker for double digit pages."""
        result = format_page_marker(9)
        assert result == "<!-- Page 10 -->"


class TestFormatFailedPageMarker:
    """Tests for failed page marker formatting."""

    def test_formats_failed_marker(self):
        """Should format failed page marker."""
        result = format_failed_page_marker(2)
        assert result == "<!-- Page 3: Conversion failed -->"


class TestCombinePageResults:
    """Tests for combining page results into markdown."""

    def test_combines_successful_pages(self):
        """Should combine successful page results."""
        results = [
            PageResult(page_index=0, status=PageStatus.SUCCESS, markdown="# Page 1 content"),
            PageResult(page_index=1, status=PageStatus.SUCCESS, markdown="# Page 2 content"),
        ]
        combined = combine_page_results(results)

        assert "<!-- Page 1 -->" in combined
        assert "# Page 1 content" in combined
        assert "<!-- Page 2 -->" in combined
        assert "# Page 2 content" in combined

    def test_handles_failed_pages(self):
        """Should include failure markers for failed pages."""
        results = [
            PageResult(page_index=0, status=PageStatus.SUCCESS, markdown="# Content"),
            PageResult(page_index=1, status=PageStatus.FAILED, error="API error"),
        ]
        combined = combine_page_results(results)

        assert "<!-- Page 1 -->" in combined
        assert "# Content" in combined
        assert "<!-- Page 2: Conversion failed -->" in combined

    def test_handles_empty_results(self):
        """Should handle empty result list."""
        combined = combine_page_results([])
        assert combined == ""


class TestResolveOutputPath:
    """Tests for output path resolution."""

    def test_uses_provided_output_path(self, tmp_path: Path):
        """Should use the provided output path."""
        input_path = tmp_path / "input.pdf"
        output_path = tmp_path / "output" / "result.md"

        result = resolve_output_path(input_path, output_path)
        assert result == output_path

    def test_generates_default_path_from_pdf(self, tmp_path: Path):
        """Should generate .md path from PDF input."""
        input_path = tmp_path / "document.pdf"

        result = resolve_output_path(input_path, None)
        assert result == tmp_path / "document.md"

    def test_generates_default_path_from_directory(self, tmp_path: Path):
        """Should generate .md path from directory input."""
        input_dir = tmp_path / "images"
        input_dir.mkdir()

        result = resolve_output_path(input_dir, None)
        assert result == tmp_path / "images.md"


class TestWriteMarkdown:
    """Tests for writing markdown to file."""

    def test_writes_content_to_file(self, tmp_path: Path):
        """Should write markdown content to file."""
        output_path = tmp_path / "output.md"
        content = "# Test Content\n\nSome text."

        write_markdown(content, output_path)

        assert output_path.exists()
        assert output_path.read_text() == content

    def test_creates_parent_directories(self, tmp_path: Path):
        """Should create parent directories if needed."""
        output_path = tmp_path / "nested" / "dir" / "output.md"
        content = "# Content"

        write_markdown(content, output_path)

        assert output_path.exists()
        assert output_path.read_text() == content

    def test_raises_error_on_write_failure(self, tmp_path: Path):
        """Should raise OutputError on write failure."""
        # Use a path that can't be written to
        output_path = tmp_path / "readonly" / "output.md"
        readonly_dir = tmp_path / "readonly"
        readonly_dir.mkdir()
        readonly_dir.chmod(0o444)

        try:
            with pytest.raises(OutputError):
                write_markdown("content", output_path)
        finally:
            # Restore permissions for cleanup
            readonly_dir.chmod(0o755)
