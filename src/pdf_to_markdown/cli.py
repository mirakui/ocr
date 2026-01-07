"""Command-line interface for PDF to Markdown conversion."""

import sys
import time
from pathlib import Path
from typing import Optional

import click

from . import __version__
from .converter import convert_pdf_to_markdown
from .gemini_client import GeminiClientError
from .models import ConversionConfig
from .pdf_handler import PDFHandlerError
from .image_handler import ImageHandlerError
from .output import OutputError


def print_error(message: str) -> None:
    """Print an error message to stderr."""
    click.echo(f"Error: {message}", err=True)


def format_time(seconds: float) -> str:
    """Format seconds into human-readable time string."""
    if seconds < 60:
        return f"{int(seconds)}s"
    elif seconds < 3600:
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{mins}m {secs}s"
    else:
        hours = int(seconds // 3600)
        mins = int((seconds % 3600) // 60)
        return f"{hours}h {mins}m"


class ProgressTracker:
    """Track progress and estimate remaining time."""

    def __init__(self, total_pages: int):
        self.total_pages = total_pages
        self.completed_pages = 0
        self._page_start_time: Optional[float] = None
        self._page_times: list[float] = []

    def page_started(self) -> None:
        """Mark the start of page processing."""
        self._page_start_time = time.time()

    def page_finished(self) -> None:
        """Mark the end of page processing."""
        if self._page_start_time is not None:
            elapsed = time.time() - self._page_start_time
            self._page_times.append(elapsed)
            self._page_start_time = None
        self.completed_pages += 1

    def get_eta(self) -> Optional[float]:
        """Get estimated time remaining in seconds."""
        if not self._page_times:
            return None
        avg_time = sum(self._page_times) / len(self._page_times)
        remaining_pages = self.total_pages - self.completed_pages
        return avg_time * remaining_pages

    def get_eta_string(self) -> str:
        """Get formatted ETA string."""
        eta = self.get_eta()
        if eta is None:
            return ""
        return f" (ETA: {format_time(eta)})"


# Global progress tracker instance
_progress_tracker: Optional[ProgressTracker] = None


def print_progress(current: int, total: int, status: str) -> None:
    """Print progress message to stdout."""
    global _progress_tracker

    if status == "processing":
        # Initialize tracker on first page
        if _progress_tracker is None or _progress_tracker.total_pages != total:
            _progress_tracker = ProgressTracker(total)
        _progress_tracker.page_started()

        eta_str = _progress_tracker.get_eta_string()
        click.echo(f"[{current}/{total}] Processing page {current}...{eta_str} ", nl=False)
    elif status == "done":
        if _progress_tracker:
            _progress_tracker.page_finished()
        click.echo("done")
    elif status == "failed":
        if _progress_tracker:
            _progress_tracker.page_finished()
        click.echo("failed")
    else:
        click.echo(status)


@click.command()
@click.argument("input_path", type=click.Path(exists=True, path_type=Path))
@click.option(
    "-o", "--output",
    type=click.Path(path_type=Path),
    default=None,
    help="Output file path (default: same directory as input with .md extension)",
)
@click.option(
    "--dpi",
    type=int,
    default=300,
    help="DPI for PDF rendering (default: 300)",
)
@click.option(
    "-r", "--retries",
    type=int,
    default=3,
    help="Number of retries for failed API calls (default: 3)",
)
@click.option(
    "-v", "--verbose",
    is_flag=True,
    default=False,
    help="Enable verbose output",
)
@click.version_option(version=__version__)
def main(
    input_path: Path,
    output: Optional[Path],
    dpi: int,
    retries: int,
    verbose: bool,
) -> None:
    """Convert PDF files or image directories to Markdown using Google Gemini API.

    INPUT_PATH can be a PDF file or a directory containing images (PNG, JPG, JPEG).

    Examples:

        pdf2md document.pdf

        pdf2md ./scanned_pages/

        pdf2md document.pdf -o output/result.md
    """
    try:
        # Create config
        config = ConversionConfig(
            output_path=output,
            max_retries=retries,
            dpi=dpi,
            verbose=verbose,
        )

        # Setup progress callback - always show progress by default
        progress_callback = print_progress

        # Show what we're converting
        if input_path.is_dir():
            click.echo(f"Converting images from {input_path}...")
        else:
            click.echo(f"Converting {input_path}...")

        # Convert
        result = convert_pdf_to_markdown(
            input_path=input_path,
            output_path=output,
            config=config,
            progress_callback=progress_callback,
        )

        # Print summary
        click.echo()
        if result.failed_pages == 0:
            click.echo(f"✓ Conversion complete: {result.output_path}")
        else:
            click.echo(f"⚠ Conversion complete with warnings: {result.output_path}")

        click.echo(f"  - Total pages: {result.total_pages}")
        click.echo(f"  - Successful: {result.successful_pages}")
        click.echo(f"  - Failed: {result.failed_pages}")

    except PDFHandlerError as e:
        print_error(str(e))
        sys.exit(1)
    except ImageHandlerError as e:
        print_error(str(e))
        sys.exit(1)
    except GeminiClientError as e:
        print_error(str(e))
        sys.exit(1)
    except OutputError as e:
        print_error(str(e))
        sys.exit(1)
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        sys.exit(2)


if __name__ == "__main__":
    main()
