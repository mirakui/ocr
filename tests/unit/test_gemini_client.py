"""Unit tests for Gemini client."""

import os
from unittest.mock import MagicMock, patch

import pytest
from PIL import Image

from pdf_to_markdown.gemini_client import (
    GeminiClient,
    GeminiClientError,
    MARKDOWN_PROMPT,
)


class TestGeminiClientInit:
    """Tests for GeminiClient initialization."""

    def test_uses_provided_api_key(self):
        """Should use API key passed to constructor."""
        client = GeminiClient(api_key="test-key")
        assert client.api_key == "test-key"

    def test_reads_api_key_from_env(self):
        """Should read API key from environment variable."""
        with patch.dict(os.environ, {"GEMINI_API_KEY": "env-key"}):
            client = GeminiClient()
            assert client.api_key == "env-key"

    def test_prefers_constructor_key_over_env(self):
        """Constructor API key should override environment variable."""
        with patch.dict(os.environ, {"GEMINI_API_KEY": "env-key"}):
            client = GeminiClient(api_key="constructor-key")
            assert client.api_key == "constructor-key"


class TestValidateApiKey:
    """Tests for API key validation."""

    def test_raises_error_when_no_key(self):
        """Should raise error when no API key is configured."""
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("GEMINI_API_KEY", None)
            client = GeminiClient(api_key=None)
            client.api_key = None  # Force no API key
            with pytest.raises(GeminiClientError) as exc_info:
                client.validate_api_key()
            assert "GEMINI_API_KEY" in str(exc_info.value)

    def test_passes_with_valid_key(self):
        """Should not raise when API key is configured."""
        client = GeminiClient(api_key="valid-key")
        client.validate_api_key()  # Should not raise


class TestConvertImageToMarkdown:
    """Tests for image to markdown conversion."""

    @patch("google.genai.Client")
    def test_converts_image_to_markdown(self, mock_client_class):
        """Should convert image and return markdown text."""
        # Setup mock
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.text = "# Test Header\n\nSome content."
        mock_client.models.generate_content.return_value = mock_response
        mock_client_class.return_value = mock_client

        client = GeminiClient(api_key="test-key")
        image = Image.new("RGB", (100, 100), color="white")
        result = client.convert_image_to_markdown(image)

        assert result == "# Test Header\n\nSome content."
        mock_client.models.generate_content.assert_called_once()

    @patch("google.genai.Client")
    def test_uses_correct_model(self, mock_client_class):
        """Should use the specified model."""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.text = "content"
        mock_client.models.generate_content.return_value = mock_response
        mock_client_class.return_value = mock_client

        client = GeminiClient(api_key="test-key", model="gemini-2.5-pro")
        image = Image.new("RGB", (100, 100))
        client.convert_image_to_markdown(image)

        call_args = mock_client.models.generate_content.call_args
        assert call_args[1]["model"] == "gemini-2.5-pro"

    @patch("google.genai.Client")
    def test_raises_error_on_api_failure(self, mock_client_class):
        """Should raise GeminiClientError on API failure."""
        mock_client = MagicMock()
        mock_client.models.generate_content.side_effect = Exception("API error")
        mock_client_class.return_value = mock_client

        client = GeminiClient(api_key="test-key")
        image = Image.new("RGB", (100, 100))

        with pytest.raises(GeminiClientError) as exc_info:
            client.convert_image_to_markdown(image)
        assert "Failed to convert image" in str(exc_info.value)
