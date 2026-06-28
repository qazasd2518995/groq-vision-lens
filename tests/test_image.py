"""Image resolution tests — fully local, no network."""
import base64

import pytest

from visionlens.image import to_data_url, ImageError


def test_http_url_passthrough():
    assert to_data_url("https://example.com/cat.jpg") == "https://example.com/cat.jpg"


def test_data_url_passthrough():
    url = "data:image/png;base64,AAAA"
    assert to_data_url(url) == url


def test_missing_file_raises():
    with pytest.raises(ImageError):
        to_data_url("/no/such/image.png")


def test_local_png_becomes_data_url(tmp_path):
    # a minimal 1x1 PNG
    png = base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    )
    p = tmp_path / "pixel.png"
    p.write_bytes(png)
    url = to_data_url(str(p))
    assert url.startswith("data:image/png;base64,")
    # round-trips back to the same bytes
    payload = url.split(",", 1)[1]
    assert base64.b64decode(payload) == png


def test_non_image_extension_raises(tmp_path):
    p = tmp_path / "notes.txt"
    p.write_text("hello")
    with pytest.raises(ImageError):
        to_data_url(str(p))
