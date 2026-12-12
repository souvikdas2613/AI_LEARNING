"""26.3.2 — Send an image to GPT-4o mini (VLM mode).

How to run:
    pip install openai pillow python-dotenv numpy
    python image_input_pipeline.py

Explained: image_input_pipeline.md · Theory: vlm_architecture.md
"""

import base64
import io
import os
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI
from PIL import Image

# --- settings ---
MODEL = "gpt-4o-mini"
IMAGE_PATH = Path(__file__).resolve().parent.parent / "sample_data" / "dog.jpg"
RESIZE = (512, 512)

load_dotenv(override=True)
if not os.getenv("OPENAI_API_KEY"):
    raise SystemExit("Set OPENAI_API_KEY in .env")
if not IMAGE_PATH.is_file():
    raise SystemExit(f"Image not found: {IMAGE_PATH}")

# Step 1 — load image
image = Image.open(IMAGE_PATH).convert("RGB").resize(RESIZE)
pixels = np.array(image)

print("Model:", MODEL)
print("Image:", IMAGE_PATH)
print("Pillow size (W×H):", image.size)
print("NumPy shape (H, W, C):", pixels.shape)
print("Sample normalized RGB:", pixels[0, 0] / 255.0)

# Step 2 — Base64 data URL
buffer = io.BytesIO()
image.save(buffer, format="JPEG")
b64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
data_url = f"data:image/jpeg;base64,{b64}"
print("Base64 length (chars):", len(b64))

# Step 3 — API (text + image = VLM mode)
client = OpenAI()
prompt = "Describe this image in three short bullet points."

for detail in ("low", "high"):
    print(f"\n--- detail={detail} ---")
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {"url": data_url, "detail": detail},
                    },
                ],
            }
        ],
        max_tokens=300,
    )
    print(response.choices[0].message.content)