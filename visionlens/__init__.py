"""visionlens — multimodal image understanding via Groq's Llama-4 vision.

    from visionlens import Lens

    lens = Lens()
    print(lens.describe("photo.jpg"))
    print(lens.ask("photo.jpg", "How many people are in this image?"))
    print(lens.ocr("receipt.png"))
    print(lens.extract("receipt.png", {"merchant": "string", "total": "number"}))
"""
from .lens import Lens
from .image import to_data_url, ImageError

__all__ = ["Lens", "to_data_url", "ImageError"]
__version__ = "0.1.0"
