"""Load and manipulate an image with Pillow, NumPy, and OpenCV (chapter 26.2)."""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
SAMPLE_DIR = SCRIPT_DIR.parent / "sample_data"
IMAGE_PATH = SAMPLE_DIR / "dog.jpg"


def main() -> None:
    if not IMAGE_PATH.is_file():
        raise SystemExit(
            f"Missing input image: {IMAGE_PATH}\n"
            "Add a photo as sample_data/dog.jpg under the chapter-26 folder."
        )

    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Load image (Pillow)
    image = Image.open(IMAGE_PATH)
    print("Image format:", image.format)
    print("Image dimensions (W, H):", image.size)
    print("Image mode:", image.mode)

    # 2. Convert to NumPy array (RGB ordering from Pillow)
    image_array = np.array(image)
    print("Array shape (H, W, C):", image_array.shape)
    print("Data type:", image_array.dtype)

    # 3. Inspect one pixel (row, col)
    row, col = min(50, image_array.shape[0] - 1), min(50, image_array.shape[1] - 1)
    print(f"Pixel at ({row}, {col}):", image_array[row, col])

    # 4. Grayscale
    grayscale = image.convert("L")
    grayscale.save(SAMPLE_DIR / "grayscale.jpg")
    print("Wrote:", SAMPLE_DIR / "grayscale.jpg")

    # 5. Resize
    resized = image.resize((256, 256))
    resized.save(SAMPLE_DIR / "resized.jpg")
    print("Wrote:", SAMPLE_DIR / "resized.jpg")

    # 6. Crop (left, upper, right, lower)
    w, h = image.size
    crop_box = (0, 0, min(200, w), min(200, h))
    cropped = image.crop(crop_box)
    cropped.save(SAMPLE_DIR / "cropped.jpg")
    print("Wrote:", SAMPLE_DIR / "cropped.jpg")

    # 7. OpenCV load (BGR channel order)
    opencv_image = cv2.imread(str(IMAGE_PATH))
    if opencv_image is None:
        raise SystemExit(f"OpenCV could not read: {IMAGE_PATH}")
    print("OpenCV shape (H, W, C):", opencv_image.shape)


if __name__ == "__main__":
    main()