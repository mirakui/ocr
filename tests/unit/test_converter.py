"""Unit tests for converter module."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from PIL import Image

from pdf_to_markdown.models import (
    ConversionConfig,
    ConversionResult,
    InputSource,
    Page,
    PageResult,
    PageStatus,
    SourceType,
)
from pdf_to_markdown.converter import (
    Converter,
    detect_input_type,
    convert_pdf_to_markdown,
)
from pdf_to_markdown.gemini_client import GeminiClientError


class TestDetectInputType:
    """Tests for input type detection."""

    def test_detects_pdf_file(self, tmp_path: Path):
        """Should detect PDF files."""
        pdf_path = tmp_path / "test.pdf"
        pdf_path.write_bytes(b"%PDF-1.4")

        source = detect_input_type(pdf_path)

        assert source.source_type == SourceType.PDF
        assert source.path == pdf_path

    def test_detects_directory(self, tmp_path: Path):
        """Should detect directories as image directories."""
        source = detect_input_type(tmp_path)

        assert source.source_type == SourceType.IMAGE_DIR
        assert source.path == tmp_path


class TestConverter:
    """Tests for Converter class."""

    @patch("pdf_to_markdown.converter.GeminiClient")
    def test_converts_single_page(self, mock_gemini_class):
        """Should convert a single page successfully."""
        # Setup mock
        mock_client = MagicMock()
        mock_client.convert_image_to_markdown.return_value = "# Converted content"
        mock_gemini_class.return_value = mock_client

        converter = Converter(ConversionConfig())
        page = Page(index=0, image=Image.new("RGB", (100, 100)), source_name="test")

        result = converter.convert_page(page)

        assert result.status == PageStatus.SUCCESS
        assert result.markdown == "# Converted content"

    @patch("pdf_to_markdown.converter.GeminiClient")
    def test_handles_conversion_failure(self, mock_gemini_class):
        """Should handle conversion failures gracefully."""
        mock_client = MagicMock()
        mock_client.convert_image_to_markdown.side_effect = GeminiClientError("API error")
        mock_gemini_class.return_value = mock_client

        config = ConversionConfig(max_retries=1, retry_delay=0.01)  # Reduce retries for test speed
        converter = Converter(config)
        page = Page(index=0, image=Image.new("RGB", (100, 100)), source_name="test")

        result = converter.convert_page(page)

        assert result.status == PageStatus.FAILED
        assert result.error is not None

    @patch("pdf_to_markdown.converter.GeminiClient")
    @patch("pdf_to_markdown.converter.extract_pages")
    def test_converts_all_pages(self, mock_extract, mock_gemini_class):
        """Should convert all pages from a PDF."""
        # Setup mocks
        mock_pages = [
            Page(index=0, image=Image.new("RGB", (100, 100)), source_name="p1"),
            Page(index=1, image=Image.new("RGB", (100, 100)), source_name="p2"),
        ]
        mock_extract.return_value = iter(mock_pages)

        mock_client = MagicMock()
        mock_client.convert_image_to_markdown.return_value = "# Content"
        mock_gemini_class.return_value = mock_client

        config = ConversionConfig()
        converter = Converter(config)
        input_source = InputSource(path=Path("/test.pdf"), source_type=SourceType.PDF)

        result = converter.convert_all(input_source)

        assert result.total_pages == 2
        assert result.successful_pages == 2
        assert result.failed_pages == 0


class TestConverterIncrementalWrite:
    """Tests for incremental file writing."""

    @patch("pdf_to_markdown.converter.GeminiClient")
    @patch("pdf_to_markdown.converter.extract_pages")
    @patch("pdf_to_markdown.converter.append_page_result")
    @patch("pdf_to_markdown.converter.init_output_file")
    def test_writes_incrementally(
        self, mock_init, mock_append, mock_extract, mock_gemini_class, tmp_path: Path
    ):
        """Should write each page to file immediately after conversion."""
        # Setup mocks
        mock_pages = [
            Page(index=0, image=Image.new("RGB", (100, 100)), source_name="p1"),
            Page(index=1, image=Image.new("RGB", (100, 100)), source_name="p2"),
        ]
        mock_extract.return_value = iter(mock_pages)

        mock_client = MagicMock()
        mock_client.convert_image_to_markdown.return_value = "# Content"
        mock_gemini_class.return_value = mock_client

        output_path = tmp_path / "output.md"
        config = ConversionConfig()
        converter = Converter(config, output_path=output_path)
        input_source = InputSource(path=Path("/test.pdf"), source_type=SourceType.PDF)

        converter.convert_all(input_source)

        # Should init file once at start
        mock_init.assert_called_once_with(output_path)
        # Should append each page
        assert mock_append.call_count == 2


class TestConvertPdfToMarkdown:
    """Tests for the main conversion function."""

    @patch("pdf_to_markdown.converter.Converter")
    @patch("pdf_to_markdown.converter.detect_input_type")
    @patch("pdf_to_markdown.converter.resolve_output_path")
    def test_full_conversion_flow(
        self,
        mock_resolve,
        mock_detect,
        mock_converter_class,
        tmp_path: Path,
    ):
        """Should execute full conversion flow."""
        # Setup mocks
        input_path = tmp_path / "test.pdf"
        output_path = tmp_path / "test.md"

        mock_resolve.return_value = output_path
        mock_detect.return_value = InputSource(path=input_path, source_type=SourceType.PDF)

        mock_result = ConversionResult(
            input_source=InputSource(path=input_path, source_type=SourceType.PDF),
            total_pages=1,
            successful_pages=1,
            failed_pages=0,
            page_results=[PageResult(page_index=0, status=PageStatus.SUCCESS, markdown="# Test")],
        )
        mock_converter = MagicMock()
        mock_converter.convert_all.return_value = mock_result
        mock_converter_class.return_value = mock_converter

        result = convert_pdf_to_markdown(input_path)

        assert result.successful_pages == 1
        # Converter should be created with output_path
        mock_converter_class.assert_called_once()
        call_kwargs = mock_converter_class.call_args[1]
        assert call_kwargs.get("output_path") == output_path
