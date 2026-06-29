# visionlens

[![CI](https://github.com/qazasd2518995/visionlens/actions/workflows/ci.yml/badge.svg)](https://github.com/qazasd2518995/visionlens/actions/workflows/ci.yml)

Multimodal image understanding via a vision-language model (Llama-4 Scout on Groq).
It exposes four operations — describe, ask, OCR, and structured extraction — over a
local file, an http(s) URL, or a data URL. The same logic is available as a Python
library, a command-line tool, and a FastAPI server.

Local files are read and base64-encoded into a data URL before the request, so
hotlink-protected URLs and private images both work without exposing them on the
public internet. Structured extraction uses the model's JSON mode for reliable output.

## Features

- Four operations: `describe`, `ask`, `ocr`, and `extract`.
- Accepts a local file path, an http(s) URL, or an existing `data:` URL.
- Local files are base64-encoded into data URLs; size and MIME type are validated.
- Structured extraction returns parsed JSON via the model's JSON mode.
- Three interfaces sharing one implementation: library, CLI, and FastAPI server.
- Transient HTTP failures (429, 500, 502, 503) are retried with exponential backoff.

## How it works

```
image ref ───> image.py ───> data URL ───> client.py ───> Groq vision API
(path/URL/data)  (resolve,      (or passed    (multimodal
                  validate)     through)       chat, JSON mode, retries)
                                                     │
                                                     ▼
                                  lens.py: describe / ask / ocr / extract
                                                     │
                          ┌──────────────────────────┼──────────────────────────┐
                          ▼                           ▼                          ▼
                      library API                   cli.py                    api.py
                    (from visionlens             (visionlens                (FastAPI
                       import Lens)               <verb> <image>)            /analyze)
```

`image.py` resolves any reference into something the API accepts: http(s) and `data:`
URLs pass through unchanged, while local files are read, size-checked, MIME-checked,
and base64-encoded into a data URL. `client.py` sends a single text-plus-image turn to
the Groq vision endpoint (OpenAI-compatible multimodal messages) with optional JSON
mode and retries. `lens.py` builds a focused prompt for each operation and returns the
result. The CLI and the FastAPI app are thin layers over `Lens`.

## Installation

Requires Python 3.10 or newer.

```bash
git clone https://github.com/qazasd2518995/visionlens.git
cd visionlens

python -m venv venv && source venv/bin/activate
pip install -e .

cp .env.example .env   # add your Groq API key (https://console.groq.com/keys)
```

## Usage

### Library

```python
from visionlens import Lens

lens = Lens()
print(lens.describe("photo.jpg"))
print(lens.ask("https://example.com/chart.png", "What is the trend?"))
print(lens.ocr("receipt.png"))
print(lens.extract("invoice.png", {"vendor": "company", "total": "amount as number"}))
```

A local path, an http(s) URL, or a `data:` URL is accepted in every method.

### CLI

```bash
visionlens describe cat.jpg
visionlens ask diagram.png "what does this flowchart show?"
visionlens ocr scan.png
visionlens extract id.png --field name="full name" --field dob="date of birth"
```

Running OCR on the bundled sample receipt:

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

Structured extraction returns JSON:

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

### API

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

The `task` field is one of `describe`, `ask`, `ocr`, or `extract`. `ask` requires a
`question`; `extract` requires a `fields` object. A `GET /healthz` endpoint is provided
for liveness checks, and interactive API documentation is served at
http://localhost:8000/docs.

## Configuration

Configuration is read from the environment (a `.env` file is loaded automatically).

| Variable | Default | Purpose |
|---|---|---|
| `GROQ_API_KEY` | (none) | Groq API key; required. |
| `VISION_MODEL` | `meta-llama/llama-4-scout-17b-16e-instruct` | Vision-language model to use. |
| `GROQ_BASE_URL` | `https://api.groq.com/openai/v1` | API base URL. |

## Testing

```bash
pip install -e . pytest
pytest -q
```

The suite contains 9 tests and requires no API key: all network calls are mocked.
Image resolution (URL passthrough, data-URL encoding, and error cases) is covered
offline, and the `Lens` operations are tested with the vision client mocked.

## Project layout

```
visionlens/
  image.py    Resolve a path, URL, or data URL into a vision-ready data URL (size and MIME checks).
  client.py   Groq vision chat (multimodal messages, JSON mode, retries).
  lens.py     describe / ask / ocr / extract.
  cli.py      Command-line entry point: visionlens <verb> <image> ...
  api.py      FastAPI app: /analyze and /analyze/upload.
tests/        Image and lens tests (network mocked).
samples/      A generated receipt image used in the examples.
```

## License

MIT. See [LICENSE](LICENSE).
</content>
</invoke>
