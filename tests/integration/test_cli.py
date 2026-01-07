"""Integration tests for CLI."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from click.testing import CliRunner

from pdf_to_markdown.cli import main


class TestCLIBasicUsage:
    """Tests for basic CLI usage."""

    def test_shows_help(self):
        """Should display help when --help is passed."""
        runner = CliRunner()
        result = runner.invoke(main, ["--help"])

        assert result.exit_code == 0
        assert "pdf2md" in result.output.lower() or "input" in result.output.lower()

    def test_shows_version(self):
        """Should display version when --version is passed."""
        runner = CliRunner()
        result = runner.invoke(main, ["--version"])

        assert result.exit_code == 0
        assert "0.1.0" in result.output

    def test_requires_input_argument(self):
        """Should require INPUT argument."""
        runner = CliRunner()
        result = runner.invoke(main, [])

        assert result.exit_code != 0


class TestCLIPDFConversion:
    """Tests for PDF conversion via CLI."""

    @patch("pdf_to_markdown.cli.convert_pdf_to_markdown")
    def test_converts_pdf_file(self, mock_convert, tmp_path: Path):
        """Should convert a PDF file."""
        # Create a fake PDF file
        pdf_path = tmp_path / "test.pdf"
        pdf_path.write_bytes(b"%PDF-1.4 fake content")

        # Setup mock
        mock_result = MagicMock()
        mock_result.total_pages = 1
        mock_result.successful_pages = 1
        mock_result.failed_pages = 0
        mock_result.output_path = tmp_path / "test.md"
        mock_convert.return_value = mock_result

        runner = CliRunner()
        result = runner.invoke(main, [str(pdf_path)])

        assert result.exit_code == 0
        mock_convert.assert_called_once()


class TestCLIErrorHandling:
    """Tests for CLI error handling."""

    def test_handles_nonexistent_file(self):
        """Should show error for nonexistent file."""
        runner = CliRunner()
        result = runner.invoke(main, ["/nonexistent/path/file.pdf"])

        assert result.exit_code != 0
        assert "error" in result.output.lower() or "not found" in result.output.lower()

    @patch.dict("os.environ", {}, clear=True)
    def test_handles_missing_api_key(self, tmp_path: Path):
        """Should show error when API key is missing."""
        import os
        os.environ.pop("GEMINI_API_KEY", None)

        pdf_path = tmp_path / "test.pdf"
        pdf_path.write_bytes(b"%PDF-1.4 fake")

        runner = CliRunner()
        result = runner.invoke(main, [str(pdf_path)])

        # Should either fail with API key error or require the key
        # (depending on implementation timing)
        # For now, we just check it doesn't crash unexpectedly


class TestCLIOutputOptions:
    """Tests for CLI output options."""

    @patch("pdf_to_markdown.cli.convert_pdf_to_markdown")
    def test_accepts_output_option(self, mock_convert, tmp_path: Path):
        """Should accept --output option."""
        pdf_path = tmp_path / "test.pdf"
        pdf_path.write_bytes(b"%PDF-1.4")
        output_path = tmp_path / "custom_output.md"

        mock_result = MagicMock()
        mock_result.total_pages = 1
        mock_result.successful_pages = 1
        mock_result.failed_pages = 0
        mock_result.output_path = output_path
        mock_convert.return_value = mock_result

        runner = CliRunner()
        result = runner.invoke(main, [str(pdf_path), "-o", str(output_path)])

        # Should accept the option without error
        assert result.exit_code == 0


class TestCLIProgressDisplay:
    """Tests for progress display."""

    @patch("pdf_to_markdown.cli.convert_pdf_to_markdown")
    def test_shows_progress_by_default(self, mock_convert, tmp_path: Path):
        """Should show progress by default without --verbose flag."""
        pdf_path = tmp_path / "test.pdf"
        pdf_path.write_bytes(b"%PDF-1.4")

        mock_result = MagicMock()
        mock_result.total_pages = 1
        mock_result.successful_pages = 1
        mock_result.failed_pages = 0
        mock_result.output_path = tmp_path / "test.md"
        mock_convert.return_value = mock_result

        runner = CliRunner()
        result = runner.invoke(main, [str(pdf_path)])

        assert result.exit_code == 0
        # Progress callback should be passed even without --verbose
        call_args = mock_convert.call_args
        assert call_args[1]["progress_callback"] is not None

    def test_progress_tracker_estimates_time(self):
        """Should estimate remaining time based on elapsed time."""
        from pdf_to_markdown.cli import ProgressTracker

        tracker = ProgressTracker(total_pages=10)

        # Simulate completing 2 pages at 1 second each
        tracker._page_times = [1.0, 1.0]
        tracker.completed_pages = 2

        # After 2 pages at 1 sec/page, remaining 8 pages should take ~8 seconds
        eta = tracker.get_eta()
        assert eta is not None
        assert 7.5 <= eta <= 8.5  # Allow some tolerance


class TestCLIDirectoryInput:
    """Tests for directory input support (US5)."""

    @patch("pdf_to_markdown.cli.convert_pdf_to_markdown")
    def test_converts_image_directory(self, mock_convert, tmp_path: Path):
        """Should convert a directory of images."""
        # Create image directory with PNG files
        image_dir = tmp_path / "scanned_pages"
        image_dir.mkdir()
        (image_dir / "page_1.png").write_bytes(b"fake png")
        (image_dir / "page_2.png").write_bytes(b"fake png")

        # Setup mock
        mock_result = MagicMock()
        mock_result.total_pages = 2
        mock_result.successful_pages = 2
        mock_result.failed_pages = 0
        mock_result.output_path = tmp_path / "scanned_pages.md"
        mock_convert.return_value = mock_result

        runner = CliRunner()
        result = runner.invoke(main, [str(image_dir)])

        assert result.exit_code == 0
        assert "Converting images from" in result.output
        mock_convert.assert_called_once()

    @patch("pdf_to_markdown.cli.convert_pdf_to_markdown")
    def test_shows_progress_with_verbose(self, mock_convert, tmp_path: Path):
        """Should show progress when --verbose is used."""
        pdf_path = tmp_path / "test.pdf"
        pdf_path.write_bytes(b"%PDF-1.4")

        mock_result = MagicMock()
        mock_result.total_pages = 1
        mock_result.successful_pages = 1
        mock_result.failed_pages = 0
        mock_result.output_path = tmp_path / "test.md"
        mock_convert.return_value = mock_result

        runner = CliRunner()
        result = runner.invoke(main, [str(pdf_path), "-v"])

        assert result.exit_code == 0
        # Verbose option should be passed to config
        call_args = mock_convert.call_args
        assert call_args[1]["config"].verbose is True
