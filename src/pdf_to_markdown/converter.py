"""Main converter orchestrating PDF to Markdown conversion."""

import time
from pathlib import Path
from typing import Callable, Iterator, Optional

from .gemini_client import GeminiClient, GeminiClientError
from .image_handler import load_images_from_directory
from .models import (
    ConversionConfig,
    ConversionResult,
    InputSource,
    Page,
    PageResult,
    PageStatus,
    SourceType,
)
from .output import append_page_result, init_output_file, resolve_output_path
from .pdf_handler import extract_pages


# Type alias for progress callback
ProgressCallback = Callable[[int, int, str], None]


def detect_input_type(path: Path) -> InputSource:
    """Detect the type of input (PDF file or image directory).

    Args:
        path: Path to the input file or directory.

    Returns:
        InputSource with detected type.
    """
    if path.is_dir():
        return InputSource(path=path, source_type=SourceType.IMAGE_DIR)
    else:
        return InputSource(path=path, source_type=SourceType.PDF)


class Converter:
    """Orchestrates the conversion process."""

    def __init__(
        self,
        config: ConversionConfig,
        progress_callback: Optional[ProgressCallback] = None,
        output_path: Optional[Path] = None,
    ):
        """Initialize the converter.

        Args:
            config: Conversion configuration.
            progress_callback: Optional callback for progress updates.
            output_path: Optional output file path for incremental writing.
        """
        self.config = config
        self.progress_callback = progress_callback
        self.output_path = output_path
        self.gemini_client = GeminiClient()

    def convert_page(self, page: Page) -> PageResult:
        """Convert a single page to markdown.

        Args:
            page: Page to convert.

        Returns:
            PageResult with conversion result.
        """
        last_error = None
        retry_delay = self.config.retry_delay

        for attempt in range(self.config.max_retries):
            try:
                markdown = self.gemini_client.convert_image_to_markdown(page.image)
                return PageResult(
                    page_index=page.index,
                    status=PageStatus.SUCCESS,
                    markdown=markdown,
                )
            except GeminiClientError as e:
                last_error = str(e)
                if attempt < self.config.max_retries - 1:
                    time.sleep(retry_delay)
                    retry_delay *= 2  # Exponential backoff

        return PageResult(
            page_index=page.index,
            status=PageStatus.FAILED,
            error=last_error,
        )

    def _get_pages(self, input_source: InputSource) -> Iterator[Page]:
        """Get pages from the input source.

        Args:
            input_source: Input source to read from.

        Yields:
            Page objects.
        """
        if input_source.source_type == SourceType.PDF:
            yield from extract_pages(input_source.path, dpi=self.config.dpi)
        else:
            yield from load_images_from_directory(input_source.path)

    def convert_all(self, input_source: InputSource) -> ConversionResult:
        """Convert all pages from an input source.

        Args:
            input_source: Input source to convert.

        Returns:
            ConversionResult with all page results.
        """
        page_results: list[PageResult] = []
        pages = list(self._get_pages(input_source))
        total_pages = len(pages)

        # Initialize output file for incremental writing
        if self.output_path:
            init_output_file(self.output_path)

        for idx, page in enumerate(pages):
            if self.progress_callback:
                self.progress_callback(page.index + 1, total_pages, "processing")

            result = self.convert_page(page)
            page_results.append(result)

            # Write page result immediately
            if self.output_path:
                append_page_result(result, self.output_path, is_first=(idx == 0))

            if self.progress_callback:
                status = "done" if result.status == PageStatus.SUCCESS else "failed"
                self.progress_callback(page.index + 1, total_pages, status)

        successful = sum(1 for r in page_results if r.status == PageStatus.SUCCESS)
        failed = sum(1 for r in page_results if r.status == PageStatus.FAILED)

        return ConversionResult(
            input_source=input_source,
            total_pages=total_pages,
            successful_pages=successful,
            failed_pages=failed,
            page_results=page_results,
        )


def convert_pdf_to_markdown(
    input_path: Path,
    output_path: Optional[Path] = None,
    config: Optional[ConversionConfig] = None,
    progress_callback: Optional[ProgressCallback] = None,
) -> ConversionResult:
    """Main function to convert a PDF or image directory to markdown.

    Args:
        input_path: Path to PDF file or image directory.
        output_path: Optional output path for the markdown file.
        config: Optional conversion configuration.
        progress_callback: Optional callback for progress updates.

    Returns:
        ConversionResult with conversion details.
    """
    if config is None:
        config = ConversionConfig()

    # Resolve paths
    input_source = detect_input_type(input_path)
    resolved_output = resolve_output_path(input_path, output_path)

    # Convert with incremental writing
    converter = Converter(config, progress_callback=progress_callback, output_path=resolved_output)
    result = converter.convert_all(input_source)
    result.output_path = resolved_output

    return result
