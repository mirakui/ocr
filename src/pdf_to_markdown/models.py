"""Data models for PDF to Markdown conversion."""

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Optional

from PIL import Image


class SourceType(Enum):
    """Type of input source."""

    PDF = "pdf"
    IMAGE_DIR = "image_dir"


class PageStatus(Enum):
    """Status of page conversion."""

    SUCCESS = "success"
    FAILED = "failed"


@dataclass
class InputSource:
    """Input source for conversion."""

    path: Path
    source_type: SourceType

    def __post_init__(self) -> None:
        """Validate and convert path to Path object."""
        if isinstance(self.path, str):
            self.path = Path(self.path)


@dataclass
class Page:
    """A single page to be processed."""

    index: int
    image: Image.Image
    source_name: str


@dataclass
class PageResult:
    """Result of converting a single page."""

    page_index: int
    status: PageStatus
    markdown: Optional[str] = None
    error: Optional[str] = None


@dataclass
class ConversionConfig:
    """Configuration for the conversion process."""

    output_path: Optional[Path] = None
    max_retries: int = 3
    retry_delay: float = 1.0
    dpi: int = 300
    verbose: bool = False

    def __post_init__(self) -> None:
        """Validate and convert output_path to Path object."""
        if isinstance(self.output_path, str):
            self.output_path = Path(self.output_path)


@dataclass
class ConversionResult:
    """Result of the entire conversion process."""

    input_source: InputSource
    total_pages: int
    successful_pages: int
    failed_pages: int
    page_results: list[PageResult] = field(default_factory=list)
    output_path: Optional[Path] = None
