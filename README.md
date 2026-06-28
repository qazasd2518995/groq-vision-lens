<div align="center">

# 👁️ visionlens — multimodal image understanding

**Describe images, answer questions about them, OCR text, and extract structured data — from a file path, a URL, or an upload.** Powered by Groq's Llama-4 vision.

[![CI](https://github.com/qazasd2518995/groq-vision-lens/actions/workflows/ci.yml/badge.svg)](https://github.com/qazasd2518995/groq-vision-lens/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Groq](https://img.shields.io/badge/VLM-Llama--4--Scout-orange)

</div>

---

`visionlens` is a clean, four-verb wrapper around a vision-language model:
**describe · ask · ocr · extract**. It handles the annoying parts for you —
local files are base64-encoded into data URLs (so hotlink-protected URLs and
private images both Just Work), and `extract` uses JSON-mode for reliable
structured output.

## ✨ Four operations

| Verb | What it does |
|---|---|
| 🖼️ `describe` | a vivid, accurate natural-language description |
| ❓ `ask` | answer a free-form question about the image |
| 🔤 `ocr` | transcribe all visible text, in reading order |
| 🧩 `extract` | pull structured fields out as validated JSON |

## 🎬 Demo

Using the bundled `samples/receipt.png`:

```bash
$ visionlens ocr samples/receipt.png
CORNER CAFE
123 Market Street
-------------------------
Cappuccino              $4.50
Almond Croissant        $3.75
Sparkling Water         $2.00
-------------------------
TOTAL                   $10.25
2026-06-29  14:32
Thank you!
```

```bash
$ visionlens extract samples/receipt.png \
    --field merchant="store name" \
    --field total="grand total as number" \
    --field date="transaction date"
{
  "merchant": "CORNER CAFE",
  "total": 10.25,
  "date": "2026-06-29"
}
```

```bash
$ visionlens ask samples/receipt.png "How much was the cappuccino?"
The cappuccino was $4.50.
```

## 🚀 Quickstart

```bash
git clone https://github.com/qazasd2518995/groq-vision-lens.git
cd groq-vision-lens

python -m venv venv && source venv/bin/activate
pip install -e .

cp .env.example .env        # paste your Groq key (https://console.groq.com/keys)
```

### Library

```python
from visionlens import Lens

lens = Lens()
print(lens.describe("photo.jpg"))
print(lens.ask("https://example.com/chart.png", "What is the trend?"))
print(lens.ocr("receipt.png"))
print(lens.extract("invoice.png", {"vendor": "company", "total": "amount as number"}))
```

Pass a **local path**, an **http(s) URL**, or a **`data:` URL** — all accepted.

### CLI

```bash
visionlens describe cat.jpg
visionlens ask diagram.png "what does this flowchart show?"
visionlens ocr scan.png
visionlens extract id.png --field name="full name" --field dob="date of birth"
```

### REST API

```bash
uvicorn visionlens.api:app --reload
```

```bash
# by URL or data URL
curl -X POST localhost:8000/analyze -H 'content-type: application/json' \
  -d '{"image":"https://example.com/cat.jpg","task":"describe"}'

# by file upload
curl -F "file=@samples/receipt.png" -F "task=ocr" localhost:8000/analyze/upload
```

Swagger UI at **http://localhost:8000/docs**.

## ⚙️ Configuration

| Variable | Default | Purpose |
|---|---|---|
| `GROQ_API_KEY` | — | **required** |
| `VISION_MODEL` | `meta-llama/llama-4-scout-17b-16e-instruct` | the VLM |

## 🧪 Tests

```bash
pip install -e . pytest
pytest -q     # 9 tests, network mocked — no API key required
```

Image resolution (URL passthrough, data-URL encoding, error cases) is fully
covered offline; the `Lens` operations are tested with the vision client mocked.

## 🗂️ Layout

```
visionlens/
  image.py    resolve path/URL/data-URL → vision-ready data URL (size + mime checks)
  client.py   Groq vision chat (multimodal messages, JSON-mode, retries)
  lens.py     describe / ask / ocr / extract
  cli.py      `visionlens <verb> <image> …`
  api.py      FastAPI /analyze + /analyze/upload
tests/        image + lens tests (network mocked)
samples/      a generated receipt image for the demo
```

## 📋 Roadmap

- [ ] Multi-image comparison ("what changed between these two?")
- [ ] Bounding-box / region grounding
- [ ] Batch a folder of images → CSV
- [ ] Automatic downscaling of oversized images

## 📄 License

MIT © Justin
