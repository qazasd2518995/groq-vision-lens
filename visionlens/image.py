"""Resolve any image reference into something the vision API accepts.

We accept:
  • an http(s) URL          → passed straight through
  • a local file path       → read + base64-encoded into a data: URL
  • an existing data: URL   → passed straight through

Local files are encoded as data URLs because public URLs are often hotlink-
protected (the API fetches them server-side and gets a 403), whereas a data URL
always works and keeps private images off the public internet.
"""
from __future__ import annotations

import base64
import mimetypes
from pathlib import Path

MAX_BYTES = 20 * 1024 * 1024  # 20 MB safety cap


class ImageError(ValueError):
    pass


def to_data_url(ref: str) -> str:
    if ref.startswith(("http://", "https://", "data:")):
        return ref

    path = Path(ref)
    if not path.exists():
        raise ImageError(f"Image not found: {ref}")
    if not path.is_file():
        raise ImageError(f"Not a file: {ref}")

    size = path.stat().st_size
    if size > MAX_BYTES:
        raise ImageError(f"Image too large ({size} bytes > {MAX_BYTES}). Resize first.")

    mime, _ = mimetypes.guess_type(str(path))
    if mime is None or not mime.startswith("image/"):
        # default to png if we can't tell but it has an image-ish extension
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
            mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
        else:
            raise ImageError(f"Unsupported image type for {ref!r} (mime={mime}).")

    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"
