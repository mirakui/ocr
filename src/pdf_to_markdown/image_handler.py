"""Image directory handling for PDF to Markdown conversion."""

import re
from pathlib import Path
from typing import Iterator

from PIL import Image

from .models import Page


SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg"}


class ImageHandlerError(Exception):
    """Exception raised for image handling errors."""

    pass


def natural_sort_key(path: Path) -> list:
    """Generate a key for natural sorting of filenames.

    This ensures that 'page_2.png' comes before 'page_10.png'.
    """
    return [
        int(text) if text.isdigit() else text.lower()
        for text in re.split(r"(\d+)", path.name)
    ]


def is_supported_image(path: Path) -> bool:
    """Check if a file is a supported image format."""
    return path.suffix.lower() in SUPPORTED_EXTENSIONS


def scan_image_directory(directory: Path) -> list[Path]:
    """Scan a directory for image files.

    Args:
        directory: Path to the directory to scan.

    Returns:
        List of image file paths, sorted by natural filename order.

    Raises:
        ImageHandlerError: If directory doesn't exist or contains no images.
    """
    if not directory.exists():
        raise ImageHandlerError(f"Directory not found: {directory}")

    if not directory.is_dir():
        raise ImageHandlerError(f"Not a directory: {directory}")

    image_files = [f for f in directory.iterdir() if f.is_file() and is_supported_image(f)]

    if not image_files:
        raise ImageHandlerError(
            f"No image files found in directory: {directory}. "
            f"Supported formats: {', '.join(SUPPORTED_EXTENSIONS)}"
        )

    return sorted(image_files, key=natural_sort_key)


def load_images_from_directory(directory: Path) -> Iterator[Page]:
    """Load images from a directory as Page objects.

    Args:
        directory: Path to the directory containing images.

    Yields:
        Page objects for each image in the directory.
    """
    image_files = scan_image_directory(directory)

    for index, image_path in enumerate(image_files):
        try:
            image = Image.open(image_path).convert("RGB")
            yield Page(index=index, image=image, source_name=image_path.name)
        except Exception as e:
            raise ImageHandlerError(f"Failed to load image {image_path}: {e}") from e
