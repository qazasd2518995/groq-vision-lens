"""Lens method tests with the vision client mocked (no network)."""
import visionlens.lens as lens_mod
from visionlens.lens import Lens


def test_describe_passes_image_through(monkeypatch):
    captured = {}

    def fake_chat(text, url, **kwargs):
        captured["text"] = text
        captured["url"] = url
        return "  A cat on a mat.  "

    monkeypatch.setattr(lens_mod.client, "vision_chat", fake_chat)
    out = Lens().describe("https://example.com/cat.jpg")
    assert out == "A cat on a mat."
    assert captured["url"] == "https://example.com/cat.jpg"
    assert "description" in captured["text"].lower()


def test_ask_includes_question(monkeypatch):
    captured = {}
    monkeypatch.setattr(
        lens_mod.client, "vision_chat",
        lambda text, url, **k: captured.update(text=text) or "Two cats.",
    )
    out = Lens().ask("https://x/y.png", "How many cats?")
    assert out == "Two cats."
    assert "How many cats?" in captured["text"]


def test_extract_returns_parsed_json(monkeypatch):
    monkeypatch.setattr(
        lens_mod.client, "vision_chat",
        lambda text, url, **k: '{"merchant": "Acme", "total": 42.5}',
    )
    out = Lens().extract("https://x/r.png", {"merchant": "store", "total": "total"})
    assert out == {"merchant": "Acme", "total": 42.5}


def test_ocr_strips_output(monkeypatch):
    monkeypatch.setattr(
        lens_mod.client, "vision_chat", lambda text, url, **k: "\nINVOICE #42\n"
    )
    assert Lens().ocr("https://x/i.png") == "INVOICE #42"
