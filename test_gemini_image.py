"""Phase 0 check: can Gemini read a photo and reply in our JSON format?

Usage: python test_gemini_image.py path/to/your_own_photo.jpg
Use only your own test photo while you are on the free tier.
"""
import base64
import io
import os
import sys

from dotenv import load_dotenv
from google import genai
from PIL import Image, ImageOps
from pydantic import BaseModel, Field

MODEL = "gemini-3.8-flash"


class PhotoCheck(BaseModel):
    description: str = Field(description="What is visible in the photo")
    lighting: str = Field(description="One specific observation about the light")
    composition: str = Field(description="One specific observation about the composition")


def clean_jpeg(path):
    """Return a resized JPEG copy of the photo without EXIF or GPS data."""
    with Image.open(path) as original:
        image = ImageOps.exif_transpose(original).convert("RGB")
    image.thumbnail((2048, 2048))

    # Copy the pixels into a blank image so that no metadata comes along.
    clean = Image.new("RGB", image.size)
    clean.paste(image)

    buffer = io.BytesIO()
    clean.save(buffer, format="JPEG", quality=85)
    return buffer.getvalue()


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)

    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("GEMINI_API_KEY is missing. Add it to your .env file.")

    client = genai.Client(api_key=api_key)
    response = client.interactions.create(
        model=MODEL,
        store=False,
        input=[
            {"type": "text", "text": "Describe this photograph for a photography club reviewer."},
            {
                "type": "image",
                "mime_type": "image/jpeg",
                "data": base64.b64encode(clean_jpeg(sys.argv[1])).decode("utf-8"),
            },
        ],
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": PhotoCheck.model_json_schema(),
        },
    )

    result = PhotoCheck.model_validate_json(response.output_text)
    print(result.model_dump_json(indent=2))
    print("\nToken usage:", response.usage)


if __name__ == "__main__":
    main()
