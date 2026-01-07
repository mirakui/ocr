"""Unit tests for image handler."""

from pathlib import Path

import pytest
from PIL import Image

from pdf_to_markdown.image_handler import (
    ImageHandlerError,
    is_supported_image,
    natural_sort_key,
    scan_image_directory,
    load_images_from_directory,
)


class TestIsSupportedImage:
    """Tests for is_supported_image function."""

    def test_supports_png(self, tmp_path: Path):
        """Should support PNG files."""
        png_file = tmp_path / "test.png"
        assert is_supported_image(png_file) is True

    def test_supports_jpg(self, tmp_path: Path):
        """Should support JPG files."""
        jpg_file = tmp_path / "test.jpg"
        assert is_supported_image(jpg_file) is True

    def test_supports_jpeg(self, tmp_path: Path):
        """Should support JPEG files."""
        jpeg_file = tmp_path / "test.jpeg"
        assert is_supported_image(jpeg_file) is True

    def test_rejects_unsupported(self, tmp_path: Path):
        """Should reject unsupported file types."""
        txt_file = tmp_path / "test.txt"
        assert is_supported_image(txt_file) is False


class TestNaturalSortKey:
    """Tests for natural_sort_key function."""

    def test_sorts_numeric_filenames(self):
        """Should sort numeric filenames naturally."""
        paths = [
            Path("page_10.png"),
            Path("page_2.png"),
            Path("page_1.png"),
        ]
        sorted_paths = sorted(paths, key=natural_sort_key)
        assert [p.name for p in sorted_paths] == ["page_1.png", "page_2.png", "page_10.png"]


class TestScanImageDirectory:
    """Tests for scan_image_directory function."""

    def test_raises_error_for_nonexistent_dir(self, tmp_path: Path):
        """Should raise error for nonexistent directory."""
        nonexistent = tmp_path / "nonexistent"
        with pytest.raises(ImageHandlerError) as exc_info:
            scan_image_directory(nonexistent)
        assert "not found" in str(exc_info.value).lower()

    def test_raises_error_for_file(self, tmp_path: Path):
        """Should raise error when path is a file."""
        file_path = tmp_path / "file.txt"
        file_path.write_text("content")
        with pytest.raises(ImageHandlerError) as exc_info:
            scan_image_directory(file_path)
        assert "not a directory" in str(exc_info.value).lower()

    def test_raises_error_for_empty_dir(self, tmp_path: Path):
        """Should raise error for directory with no images."""
        with pytest.raises(ImageHandlerError) as exc_info:
            scan_image_directory(tmp_path)
        assert "no image files" in str(exc_info.value).lower()

    def test_finds_image_files(self, tmp_path: Path):
        """Should find all supported image files."""
        (tmp_path / "page_1.png").write_bytes(b"fake png")
        (tmp_path / "page_2.jpg").write_bytes(b"fake jpg")
        (tmp_path / "readme.txt").write_text("not an image")

        files = scan_image_directory(tmp_path)

        assert len(files) == 2
        assert files[0].name == "page_1.png"
        assert files[1].name == "page_2.jpg"

    def test_sorts_files_naturally(self, tmp_path: Path):
        """Should sort files in natural order."""
        (tmp_path / "page_10.png").write_bytes(b"fake")
        (tmp_path / "page_2.png").write_bytes(b"fake")
        (tmp_path / "page_1.png").write_bytes(b"fake")

        files = scan_image_directory(tmp_path)

        assert [f.name for f in files] == ["page_1.png", "page_2.png", "page_10.png"]


class TestLoadImagesFromDirectory:
    """Tests for load_images_from_directory function."""

    def test_loads_images_as_pages(self, tmp_path: Path):
        """Should load images as Page objects."""
        # Create valid PNG images
        for i in range(2):
            img = Image.new("RGB", (100, 100), color="white")
            img.save(tmp_path / f"page_{i + 1}.png")

        pages = list(load_images_from_directory(tmp_path))

        assert len(pages) == 2
        assert pages[0].index == 0
        assert pages[1].index == 1
        assert isinstance(pages[0].image, Image.Image)
