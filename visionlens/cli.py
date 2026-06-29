"""CLI for image understanding.

    python -m visionlens.cli describe photo.jpg
    python -m visionlens.cli ask photo.jpg "how many cats are there?"
    python -m visionlens.cli ocr receipt.png
    python -m visionlens.cli extract receipt.png --field merchant=store --field total="grand total"
    python -m visionlens.cli describe https://example.com/cat.jpg
"""
from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .image import ImageError
from .lens import Lens


def _kv(pairs: list[str]) -> dict[str, str]:
    out: dict[str, str] = {}
    for p in pairs:
        if "=" not in p:
            raise SystemExit(f"--field expects name=description, got: {p}")
        name, desc = p.split("=", 1)
        out[name.strip()] = desc.strip()
    return out


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(
        prog="visionlens",
        description="Multimodal image understanding (describe/ask/ocr/extract) via Groq.",
    )
    p.add_argument("--version", action="version", version=f"visionlens {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    d = sub.add_parser("describe", help="describe an image")
    d.add_argument("image")

    a = sub.add_parser("ask", help="ask a question about an image")
    a.add_argument("image")
    a.add_argument("question")

    o = sub.add_parser("ocr", help="transcribe text in an image")
    o.add_argument("image")

    e = sub.add_parser("extract", help="extract structured fields as JSON")
    e.add_argument("image")
    e.add_argument("--field", action="append", default=[], metavar="name=desc",
                   help="repeatable; e.g. --field total='grand total'")

    args = p.parse_args(argv)
    lens = Lens()

    try:
        if args.command == "describe":
            print(lens.describe(args.image))
        elif args.command == "ask":
            print(lens.ask(args.image, args.question))
        elif args.command == "ocr":
            print(lens.ocr(args.image))
        elif args.command == "extract":
            if not args.field:
                raise SystemExit("extract needs at least one --field name=description")
            print(json.dumps(lens.extract(args.image, _kv(args.field)), indent=2, ensure_ascii=False))
    except ImageError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
