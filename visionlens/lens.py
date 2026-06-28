"""Lens — high-level image-understanding operations.

Each method resolves the image to a data URL, crafts a focused prompt, and calls
the vision model. `extract()` uses JSON-mode for structured visual extraction.
"""
from __future__ import annotations

from . import client
from .image import to_data_url


class Lens:
    def __init__(self, *, model: str | None = None) -> None:
        # model override flows through env in client; kept here for a clean API
        self._model = model

    def describe(self, image: str, *, detail: str = "a vivid, accurate") -> str:
        """Return a natural-language description of the image."""
        url = to_data_url(image)
        return client.vision_chat(
            f"Give {detail} description of this image. Be specific about objects, "
            f"setting, colours, text and any notable details.",
            url,
        ).strip()

    def ask(self, image: str, question: str) -> str:
        """Answer a free-form question about the image."""
        url = to_data_url(image)
        return client.vision_chat(
            f"Answer this question about the image accurately and concisely. "
            f"If the image doesn't contain the answer, say so.\n\nQuestion: {question}",
            url,
        ).strip()

    def ocr(self, image: str) -> str:
        """Transcribe visible text from the image (reading order)."""
        url = to_data_url(image)
        return client.vision_chat(
            "Transcribe ALL visible text in this image exactly, preserving reading "
            "order and line breaks. Output only the text, no commentary. If there is "
            "no text, output: [no text found].",
            url,
            max_tokens=1500,
        ).strip()

    def extract(self, image: str, fields: dict[str, str]) -> dict:
        """Extract structured fields from the image as JSON.

        ``fields`` maps field name → type/description, e.g.
            {"merchant": "store name", "total": "grand total number", "date": "date"}
        """
        url = to_data_url(image)
        spec = "\n".join(f'  - "{k}": {v}' for k, v in fields.items())
        prompt = (
            "Extract the following fields from the image and respond as a JSON object. "
            "Use null for anything not visible. Do not invent values.\n\n"
            f"Fields:\n{spec}"
        )
        content = client.vision_chat(prompt, url, json_mode=True)
        return client.parse_json(content)
