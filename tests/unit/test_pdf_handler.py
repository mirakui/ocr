"""Unit tests for PDF handler."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from PIL import Image

from pdf_to_markdown.pdf_handler import (
    PDFHandlerError,
    extract_pages,
    get_page_count,
    validate_pdf_file,
)


class TestValidatePdfFile:
    """Tests for validate_pdf_file function."""

    def test_raises_error_for_nonexistent_file(self, tmp_path: Path):
        """Should raise error when file doesn't exist."""
        nonexistent = tmp_path / "nonexistent.pdf"
        with pytest.raises(PDFHandlerError) as exc_info:
            validate_pdf_file(nonexistent)
        assert "File not found" in str(exc_info.value)

    def test_raises_error_for_non_pdf_extension(self, tmp_path: Path):
        """Should raise error for non-PDF files."""
        txt_file = tmp_path / "test.txt"
        txt_file.write_text("not a pdf")
        with pytest.raises(PDFHandlerError) as exc_info:
            validate_pdf_file(txt_file)
        assert "Invalid PDF file" in str(exc_info.value)

    def test_raises_error_for_directory(self, tmp_path: Path):
        """Should raise error when path is a directory."""
        with pytest.raises(PDFHandlerError) as exc_info:
            validate_pdf_file(tmp_path)
        assert "Not a file" in str(exc_info.value)


class TestExtractPages:
    """Tests for extract_pages function."""

    def test_raises_error_for_invalid_pdf(self, tmp_path: Path):
        """Should raise error for invalid PDF files."""
        invalid_pdf = tmp_path / "invalid.pdf"
        invalid_pdf.write_text("not a valid pdf content")
        with pytest.raises(PDFHandlerError) as exc_info:
            list(extract_pages(invalid_pdf))
        assert "Invalid PDF file" in str(exc_info.value)

    @patch("pdf_to_markdown.pdf_handler.pdfium.PdfDocument")
    def test_extracts_pages_as_images(self, mock_pdf_doc, tmp_path: Path):
        """Should extract pages as PIL Images."""
        # Create a mock PDF document
        pdf_path = tmp_path / "test.pdf"
        pdf_path.write_bytes(b"%PDF-1.4 fake pdf content")

        mock_page = MagicMock()
        mock_bitmap = MagicMock()
        mock_image = Image.new("RGB", (100, 100), color="white")
        mock_bitmap.to_pil.return_value = mock_image

        mock_page.render.return_value = mock_bitmap
        mock_pdf_instance = MagicMock()
        mock_pdf_instance.__enter__.return_value = mock_pdf_instance
        mock_pdf_instance.__exit__.return_value = None
        mock_pdf_instance.__iter__.return_value = iter([mock_page])
        mock_pdf_instance.__len__.return_value = 1
        mock_pdf_doc.return_value = mock_pdf_instance

        pages = list(extract_pages(pdf_path))

        assert len(pages) == 1
        assert pages[0].index == 0
        assert isinstance(pages[0].image, Image.Image)

    @patch("pdf_to_markdown.pdf_handler.pdfium.PdfDocument")
    def test_respects_dpi_setting(self, mock_pdf_doc, tmp_path: Path):
        """Should use specified DPI for rendering."""
        pdf_path = tmp_path / "test.pdf"
        pdf_path.write_bytes(b"%PDF-1.4 fake pdf content")

        mock_page = MagicMock()
        mock_bitmap = MagicMock()
        mock_bitmap.to_pil.return_value = Image.new("RGB", (100, 100))
        mock_page.render.return_value = mock_bitmap

        mock_pdf_instance = MagicMock()
        mock_pdf_instance.__enter__.return_value = mock_pdf_instance
        mock_pdf_instance.__exit__.return_value = None
        mock_pdf_instance.__iter__.return_value = iter([mock_page])
        mock_pdf_instance.__len__.return_value = 1
        mock_pdf_doc.return_value = mock_pdf_instance

        list(extract_pages(pdf_path, dpi=150))

        # Scale should be 150/72 ≈ 2.083
        mock_page.render.assert_called_once()
        call_kwargs = mock_page.render.call_args
        assert call_kwargs[1]["scale"] == pytest.approx(150 / 72, rel=0.01)
