"""FastAPI server for image understanding.

    uvicorn visionlens.api:app --reload

Accepts either an image URL or a base64 data URL in the JSON body, plus a file
upload variant for convenience.
"""
from __future__ import annotations

import base64

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field

from . import __version__
from .client import VisionError
from .image import ImageError
from .lens import Lens

app = FastAPI(
    title="visionlens API",
    version=__version__,
    description="Multimodal image understanding (describe / ask / ocr / extract) via Groq.",
)

lens = Lens()


class AnalyzeIn(BaseModel):
    image: str = Field(..., description="http(s) URL or data: URL")
    task: str = Field("describe", description="describe | ask | ocr | extract")
    question: str | None = None
    fields: dict[str, str] | None = None


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


def _run(lens_: Lens, task: str, image: str, question: str | None, fields: dict | None):
    if task == "describe":
        return {"result": lens_.describe(image)}
    if task == "ocr":
        return {"result": lens_.ocr(image)}
    if task == "ask":
        if not question:
            raise HTTPException(status_code=400, detail="`question` is required for task=ask")
        return {"result": lens_.ask(image, question)}
    if task == "extract":
        if not fields:
            raise HTTPException(status_code=400, detail="`fields` is required for task=extract")
        return {"result": lens_.extract(image, fields)}
    raise HTTPException(status_code=400, detail=f"Unknown task: {task}")


@app.post("/analyze")
def analyze(body: AnalyzeIn) -> dict:
    try:
        return _run(lens, body.task, body.image, body.question, body.fields)
    except (ImageError, VisionError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/analyze/upload")
async def analyze_upload(
    file: UploadFile = File(...),
    task: str = Form("describe"),
    question: str | None = Form(None),
) -> dict:
    raw = await file.read()
    mime = file.content_type or "image/png"
    data_url = f"data:{mime};base64,{base64.b64encode(raw).decode()}"
    try:
        return _run(lens, task, data_url, question, None)
    except (ImageError, VisionError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
