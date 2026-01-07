"""Pytest fixtures for pdf_to_markdown tests."""

import os
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from PIL import Image


@pytest.fixture
def sample_image() -> Image.Image:
    """Create a simple test image."""
    img = Image.new("RGB", (100, 100), color="white")
    return img


@pytest.fixture
def temp_pdf(tmp_path: Path) -> Path:
    """Create a temporary PDF file path for testing."""
    pdf_path = tmp_path / "test.pdf"
    return pdf_path


@pytest.fixture
def temp_output_dir(tmp_path: Path) -> Path:
    """Create a temporary output directory."""
    output_dir = tmp_path / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


@pytest.fixture
def mock_gemini_response() -> str:
    """Sample Gemini API response content."""
    return "# Test Document\n\nThis is a test paragraph.\n\n- Item 1\n- Item 2\n"


@pytest.fixture
def mock_gemini_client(mock_gemini_response: str) -> MagicMock:
    """Mock Gemini client for testing."""
    client = MagicMock()
    response = MagicMock()
    response.text = mock_gemini_response
    client.models.generate_content.return_value = response
    return client


@pytest.fixture(autouse=True)
def set_test_env():
    """Set environment variables for testing."""
    original_env = os.environ.copy()
    os.environ["GEMINI_API_KEY"] = "test-api-key"
    yield
    os.environ.clear()
    os.environ.update(original_env)
