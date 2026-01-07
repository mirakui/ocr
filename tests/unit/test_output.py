"""Unit tests for markdown output handler."""

from pathlib import Path

import pytest

from pdf_to_markdown.models import PageResult, PageStatus
from pdf_to_markdown.output import (
    OutputError,
    format_page_marker,
    format_failed_page_marker,
    format_page_content,
    combine_page_results,
    write_markdown,
    resolve_output_path,
    init_output_file,
    append_page_result,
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


class TestFormatPageContent:
    """Tests for formatting single page content."""

    def test_formats_successful_page(self):
        """Should format successful page with marker and content."""
        result = PageResult(page_index=0, status=PageStatus.SUCCESS, markdown="# Hello")
        content = format_page_content(result)

        assert content == "<!-- Page 1 -->\n\n# Hello"

    def test_formats_failed_page(self):
        """Should format failed page with failure marker."""
        result = PageResult(page_index=1, status=PageStatus.FAILED, error="API error")
        content = format_page_content(result)

        assert content == "<!-- Page 2: Conversion failed -->"


class TestInitOutputFile:
    """Tests for initializing output file."""

    def test_creates_empty_file(self, tmp_path: Path):
        """Should create an empty output file."""
        output_path = tmp_path / "output.md"

        init_output_file(output_path)

        assert output_path.exists()
        assert output_path.read_text() == ""

    def test_creates_parent_directories(self, tmp_path: Path):
        """Should create parent directories if needed."""
        output_path = tmp_path / "nested" / "dir" / "output.md"

        init_output_file(output_path)

        assert output_path.exists()

    def test_clears_existing_file(self, tmp_path: Path):
        """Should clear existing file content."""
        output_path = tmp_path / "output.md"
        output_path.write_text("old content")

        init_output_file(output_path)

        assert output_path.read_text() == ""


class TestAppendPageResult:
    """Tests for appending page results to file."""

    def test_appends_first_page(self, tmp_path: Path):
        """Should append first page without leading separator."""
        output_path = tmp_path / "output.md"
        init_output_file(output_path)

        result = PageResult(page_index=0, status=PageStatus.SUCCESS, markdown="# Page 1")
        append_page_result(result, output_path, is_first=True)

        content = output_path.read_text()
        assert content == "<!-- Page 1 -->\n\n# Page 1"

    def test_appends_subsequent_page(self, tmp_path: Path):
        """Should append subsequent page with separator."""
        output_path = tmp_path / "output.md"
        init_output_file(output_path)

        # Add first page
        result1 = PageResult(page_index=0, status=PageStatus.SUCCESS, markdown="# Page 1")
        append_page_result(result1, output_path, is_first=True)

        # Add second page
        result2 = PageResult(page_index=1, status=PageStatus.SUCCESS, markdown="# Page 2")
        append_page_result(result2, output_path, is_first=False)

        content = output_path.read_text()
        assert "<!-- Page 1 -->" in content
        assert "# Page 1" in content
        assert "<!-- Page 2 -->" in content
        assert "# Page 2" in content
        # Should have separator between pages
        assert "\n\n<!-- Page 2 -->" in content

    def test_appends_failed_page(self, tmp_path: Path):
        """Should append failed page marker."""
        output_path = tmp_path / "output.md"
        init_output_file(output_path)

        result = PageResult(page_index=0, status=PageStatus.FAILED, error="Error")
        append_page_result(result, output_path, is_first=True)

        content = output_path.read_text()
        assert content == "<!-- Page 1: Conversion failed -->"
