"""26.3.3 — Ask questions about an image (VQA).

How to run:
    pip install openai pillow python-dotenv
    python visual_question_answering.py
"""

import base64
import io
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from PIL import Image

MODEL = "gpt-4o-mini"
IMAGE_PATH = Path(__file__).resolve().parent.parent / "sample_data" / "dog.jpg"

QUESTIONS = [
    "What objects are visible in this image? List them.",
    "What is happening in this scene?",
    "How are the main objects or subjects related to each other and to the background?",
    "Is there anything unusual or unexpected? If not, say so briefly.",
]

load_dotenv(override=True)
if not os.getenv("OPENAI_API_KEY"):
    raise SystemExit("Set OPENAI_API_KEY in .env")
if not IMAGE_PATH.is_file():
    raise SystemExit(f"Image not found: {IMAGE_PATH}")

image = Image.open(IMAGE_PATH).convert("RGB").resize((768, 768))
buffer = io.BytesIO()
image.save(buffer, format="JPEG")
data_url = "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode("utf-8")

client = OpenAI()
print("Model:", MODEL, "| Image:", IMAGE_PATH.name, "\n")

for i, question in enumerate(QUESTIONS, 1):
    print(f"### Q{i}: {question}")
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": question},
                    {
                        "type": "image_url",
                        "image_url": {"url": data_url, "detail": "high"},
                    },
                ],
            }
        ],
        max_tokens=400,
    )
    print(response.choices[0].message.content)
    print()