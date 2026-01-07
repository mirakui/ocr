"""Gemini API client for converting images to Markdown."""

import io
import os
from typing import Optional

from PIL import Image

# Placeholder for google.genai import - will be used when API is called
# from google import genai
# from google.genai import types


MARKDOWN_PROMPT = """
Convert this document page to Markdown format.
- Preserve headings with # levels based on visual hierarchy
- Format tables in Markdown syntax
- Maintain lists (bullet and numbered), bold, and italic formatting
- Output only Markdown content, no explanations or code blocks
"""


class GeminiClientError(Exception):
    """Exception raised for Gemini API errors."""

    pass


class GeminiClient:
    """Client for interacting with Google Gemini API."""

    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-2.5-flash"):
        """Initialize the Gemini client.

        Args:
            api_key: Google Gemini API key. If not provided, reads from GEMINI_API_KEY env var.
            model: The Gemini model to use.
        """
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        self.model = model
        self._client = None

    def validate_api_key(self) -> None:
        """Validate that an API key is available.

        Raises:
            GeminiClientError: If no API key is configured.
        """
        if not self.api_key:
            raise GeminiClientError(
                "GEMINI_API_KEY environment variable is not set. "
                "Please set it with your Google Gemini API key."
            )

    def _get_client(self):
        """Get or create the Gemini client instance."""
        if self._client is None:
            self.validate_api_key()
            from google import genai

            self._client = genai.Client(api_key=self.api_key)
        return self._client

    def convert_image_to_markdown(self, image: Image.Image) -> str:
        """Convert an image to Markdown text using Gemini API.

        Args:
            image: PIL Image to convert.

        Returns:
            Markdown text extracted from the image.

        Raises:
            GeminiClientError: If the API call fails.
        """
        from google.genai import types

        client = self._get_client()

        # Convert PIL Image to bytes
        img_bytes = io.BytesIO()
        image.save(img_bytes, format="PNG")
        img_bytes.seek(0)

        try:
            response = client.models.generate_content(
                model=self.model,
                contents=[
                    types.Part.from_bytes(data=img_bytes.read(), mime_type="image/png"),
                    MARKDOWN_PROMPT,
                ],
            )
            return response.text
        except Exception as e:
            raise GeminiClientError(f"Failed to convert image: {e}") from e
