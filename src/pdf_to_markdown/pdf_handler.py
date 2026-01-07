"""PDF handling for PDF to Markdown conversion."""

from pathlib import Path
from typing import Iterator

import pypdfium2 as pdfium
from PIL import Image

from .models import Page


class PDFHandlerError(Exception):
    """Exception raised for PDF handling errors."""

    pass


def validate_pdf_file(pdf_path: Path) -> None:
    """Validate that a file exists and is a valid PDF.

    Args:
        pdf_path: Path to the PDF file.

    Raises:
        PDFHandlerError: If the file doesn't exist or is not a valid PDF.
    """
    if not pdf_path.exists():
        raise PDFHandlerError(f"File not found: {pdf_path}")

    if not pdf_path.is_file():
        raise PDFHandlerError(f"Not a file: {pdf_path}")

    if pdf_path.suffix.lower() != ".pdf":
        raise PDFHandlerError(f"Invalid PDF file: {pdf_path}")

    # Try to open the PDF to validate it
    try:
        with pdfium.PdfDocument(str(pdf_path)) as pdf:
            _ = len(pdf)
    except Exception as e:
        raise PDFHandlerError(f"Invalid PDF file: {pdf_path}. Error: {e}") from e


def get_page_count(pdf_path: Path) -> int:
    """Get the number of pages in a PDF file.

    Args:
        pdf_path: Path to the PDF file.

    Returns:
        Number of pages in the PDF.
    """
    with pdfium.PdfDocument(str(pdf_path)) as pdf:
        return len(pdf)


def extract_pages(pdf_path: Path, dpi: int = 300) -> Iterator[Page]:
    """Extract pages from a PDF as images.

    Args:
        pdf_path: Path to the PDF file.
        dpi: Resolution for rendering pages (default: 300).

    Yields:
        Page objects for each page in the PDF.

    Raises:
        PDFHandlerError: If the PDF cannot be processed.
    """
    validate_pdf_file(pdf_path)

    scale = dpi / 72  # PDFium base is 72 DPI

    try:
        with pdfium.PdfDocument(str(pdf_path)) as pdf:
            for index, page in enumerate(pdf):
                bitmap = page.render(scale=scale)
                pil_image = bitmap.to_pil().convert("RGB")
                yield Page(
                    index=index,
                    image=pil_image,
                    source_name=f"{pdf_path.name}:page{index + 1}",
                )
    except PDFHandlerError:
        raise
    except Exception as e:
        raise PDFHandlerError(f"Failed to extract pages from {pdf_path}: {e}") from e
