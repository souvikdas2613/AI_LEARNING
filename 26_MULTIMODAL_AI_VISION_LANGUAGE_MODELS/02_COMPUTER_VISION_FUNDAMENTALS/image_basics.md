# `image_basics.py` — explained

Notes for [`image_basics.py`](./image_basics.py). Theory: [`theory.md`](./theory.md) §4–§5.

---

## Requirements

```bash
pip install numpy pillow opencv-python
```

| Library | Official documentation | Installation | Import in code |
|---------|------------------------|--------------|----------------|
| **NumPy** | [numpy.org/doc](https://numpy.org/doc/) | `pip install numpy` | `import numpy as np` |
| **Pillow** | [pillow.readthedocs.io](https://pillow.readthedocs.io/) | `pip install pillow` | `from PIL import Image` |
| **OpenCV** | [docs.opencv.org](https://docs.opencv.org/) | `pip install opencv-python` | `import cv2` |

(`opencv-python` is the PyPI package name; the Python module is always **`cv2`**.)

---

## Why these PIP packages? (utility, not just imports)

None of these ship with the Python standard library. Images in a learning repo are **files + numeric arrays + CV algorithms** — different layers, so the ecosystem split them into focused packages you install with **pip**.

### `numpy` — Numerical Python (foundation)

| | |
|--|--|
| **Name** | **NumPy** = **Num**erical **Py**thon (the `pip` package is `numpy`, imported as `import numpy as np`). |
| **What it is** | Fast **n-dimensional arrays** (`ndarray`) and math on them. |
| **Why it exists** | Python lists are slow and awkward for millions of pixel values. NumPy stores data in contiguous memory so C/Fortran libraries (OpenCV, PyTorch) can work on the same buffer. |
| **Utility beyond this lab** | Almost every ML stack: **PyTorch tensors** interoperate with NumPy, **pandas** builds on it, preprocessing stats (mean/std), batch dimensions. |
| **In `image_basics.py`** | `np.array(image)` exposes **shape**, **dtype** `uint8`, and **per-pixel** RGB values — the same view a model ultimately consumes. |
| **If you skipped it** | You could use Pillow pixels one-by-one, but you would not see the `(H, W, C)` tensor mental model used in classification/detection. |

### `pillow` — read/write and edit image files (PIL fork)

| | |
|--|--|
| **What it is** | **Pillow** — maintained fork of PIL (Python Imaging Library). |
| **Why it exists** | Opening JPEG/PNG/WebP, converting modes (RGB ↔ grayscale), resize/crop/save without pulling in a full computer-vision C++ stack. Simple **“image as an object I can edit.”** |
| **Utility beyond this lab** | Thumbnails, format conversion, building datasets, quick fixes before sending an image to an API; pairs well with NumPy and TorchVision. |
| **In `image_basics.py`** | `Image.open`, `convert("L")`, `resize`, `crop`, `save` — all **file-based** transforms **before** any neural network. |
| **If you skipped it** | OpenCV can load/save too, but Pillow’s API is often clearer for basic edits; many tutorials start here. |

### `opencv-python` — OpenCV bindings for Python (`cv2`)

| | |
|--|--|
| **What it is** | Python wrapper around **OpenCV** (open-source computer vision library, C++ core). |
| **Why it exists** | CV needs more than resize: filters, contours, camera/video I/O, drawing **bounding boxes**, morphological ops, calibration — at scale. |
| **Utility beyond this lab** | [`object_detection.ipynb`](./object_detection.ipynb) saves annotated images with **`cv2.imwrite`**; video frames, live cameras, and many YOLO examples assume OpenCV-style **BGR** images. |
| **In `image_basics.py`** | Only **`cv2.imread`** + print shape — to prove the **same JPG** becomes a NumPy array in **BGR** order (contrast with Pillow’s **RGB**). |
| **If you skipped it** | This script still runs for Pillow+NumPy steps; you would miss the BGR lesson and be unprepared for the detection lab output. |

**Note:** PyPI also has `opencv-python-headless` (no GUI windows) — fine for servers; this chapter only writes files.

### How they work together in practice

```text
        ┌─────────────────────────────────────────┐
        │  pip install once per environment      │
        │  numpy · pillow · opencv-python       │
        └─────────────────────────────────────────┘
                              │
        dog.jpg on disk       ▼
              ┌───────────────┴───────────────┐
              │                               │
         Pillow (Image)                   cv2.imread
         load / edit / save                  load BGR
              │                               │
              └───────────────┬───────────────┘
                              ▼
                         NumPy ndarray
                    (shape, dtype, pixels)
                              │
                              ▼
              later: torch tensor · Hugging Face · YOLO
```

You install **three** packages because **no single pip package** is the whole story: Pillow for friendly file ops, NumPy for the numeric lingua franca, OpenCV for serious CV pipelines (and BGR convention).

---

## How to run

Put a test image at `../sample_data/dog.jpg` (folder next to `02_COMPUTER_VISION_FUNDAMENTALS/`).

```bash
python image_basics.py
```

Outputs (under `../sample_data/`): `grayscale.jpg`, `resized.jpg`, `cropped.jpg`.

---

## What this script does (one sentence)

Loads one image, prints metadata and a sample pixel, applies **grayscale / resize / crop**, then loads the same file with **OpenCV** to show **BGR** array shape.

---

## Imports — what each line is for

Top of [`image_basics.py`](./image_basics.py):

```python
from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from PIL import Image
```

### Standard library

| Import | Role in this script |
|--------|---------------------|
| `from __future__ import annotations` | Lets type hints (e.g. `-> None`) use modern syntax; optional for learning scripts but good habit. |
| `Path` from `pathlib` | Build paths to `sample_data/dog.jpg` in a portable way (no hard-coded OS slashes). |

### Third-party — the three imaging stack pieces

| Import | Install name | What it is | What we use it for **here** |
|--------|--------------|------------|------------------------------|
| `PIL.Image` | **pillow** | **Pillow** — Python Imaging Library fork | **Open** JPEG/PNG, **convert** to grayscale (`L`), **resize**, **crop**, **save** files. Friendly API for “edit this photo on disk.” |
| `numpy as np` | **numpy** | Numerical arrays | Turn a Pillow image into a **grid of numbers** (`np.array(image)`), read **shape** `(H, W, C)`, **dtype** `uint8`, and **one pixel** `[R, G, B]`. Models and OpenCV both think in arrays. |
| `cv2` | **opencv-python** | **OpenCV** computer-vision library | **`cv2.imread`** — second way to load the same file into an array for CV pipelines. Uses **BGR** channel order (not RGB). Used heavily in detection later ([`object_detection.ipynb`](./object_detection.ipynb)). |

### Why three libraries in one small script?

They overlap a little but each has a typical job in ML projects:

```text
Pillow     → easy load / save / simple transforms (PIL Image object)
NumPy      → inspect raw pixel matrix (what the math sees)
OpenCV     → BGR arrays, drawing boxes, video, many CV tutorials
```

You are **not** required to use all three on every project. This lab shows the **hand-off**: file → Pillow → NumPy → (later) torch tensor; and the same file → OpenCV with **different channel order**.

### Mental picture

```text
dog.jpg on disk
      │
      ├─ Image.open()     ──► Pillow Image  ──► convert / resize / crop ──► save .jpg
      │
      ├─ np.array(image) ──► ndarray (H,W,C) RGB, uint8
      │
      └─ cv2.imread()    ──► ndarray (H,W,C) BGR, uint8
```

---

## Flow (steps in `main()`)

```text
dog.jpg
   ├─ Pillow open → print format, size, mode
   ├─ NumPy array → shape, dtype, one pixel
   ├─ convert("L") → grayscale.jpg
   ├─ resize(256×256) → resized.jpg
   ├─ crop box → cropped.jpg
   └─ cv2.imread → print (H, W, C)  [BGR]
```

---

## Paths

```python
SCRIPT_DIR = Path(__file__).resolve().parent
SAMPLE_DIR = SCRIPT_DIR.parent / "sample_data"
IMAGE_PATH = SAMPLE_DIR / "dog.jpg"
```

| Variable | Meaning |
|----------|---------|
| `SCRIPT_DIR` | Folder containing this `.py` file |
| `SAMPLE_DIR` | Shared `sample_data` under topic **26** |
| `IMAGE_PATH` | Input photo |

The script exits with a clear message if `dog.jpg` is missing.

---

## Step 1 — Load with Pillow (`Image`)

```python
image = Image.open(IMAGE_PATH)
```

| Print | Meaning |
|-------|---------|
| `format` | JPEG, PNG, … |
| `size` | **(width, height)** in pixels — note order is **W, H**, not H, W |
| `mode` | `RGB`, `RGBA`, `L` (grayscale), … |

`Image` is a **Pillow** object, not a NumPy array yet. Channel order when converted to array is **RGB**.

---

## Step 2 — NumPy array (`np`)

```python
image_array = np.array(image)
```

### What this line does

| Before | After |
|--------|--------|
| `image` — Pillow **`Image`** object (metadata + pixels inside the library) | `image_array` — **`numpy.ndarray`** (plain grid of numbers in memory) |

`np.array(image)` **copies** the pixel data from the Pillow image into a NumPy **ndarray** so you can use `.shape`, `.dtype`, indexing, and math the way ML code expects.

```text
Image.open("dog.jpg")  →  PIL Image  →  np.array(image)  →  ndarray (H, W, C)
     file on disk            object            numbers Python can slice and print
```

**Channel count follows `image.mode`:**

| Pillow `mode` | Typical `shape` |
|---------------|-----------------|
| `RGB` | `(H, W, 3)` |
| `RGBA` | `(H, W, 4)` |
| `L` (grayscale) | `(H, W)` — no channel axis |

Our script loads a normal color photo, so you usually see **`(height, width, 3)`** and **`dtype` `uint8`** (integers 0–255).

**Pillow vs NumPy size order:** `image.size` is **`(width, height)`**; `image_array.shape` is **`(height, width, …)`** — easy to mix up when reading prints.

| Field on `image_array` | Typical value | Meaning |
|-------|---------------|---------|
| `.shape` | `(480, 640, 3)` | **Height**, **width**, **channels** |
| `.dtype` | `uint8` | 0–255 integers per channel |
| `[row, col]` | e.g. `[123, 98, 64]` | One pixel’s **R, G, B** (RGB order from Pillow) |

Indexing is **`[row, column]`** = **`[y, x]`** (row down, column across).

The file on disk is unchanged; only an **in-memory** array is created for inspection and (in other scripts) preprocessing before a model.

### Step 2b — Inspect one pixel (lines 36–38)

```python
# 3. Inspect one pixel (row, col)
row, col = min(50, image_array.shape[0] - 1), min(50, image_array.shape[1] - 1)
print(f"Pixel at ({row}, {col}):", image_array[row, col])
```

| Piece | Meaning |
|-------|---------|
| `shape[0]` | **Height** = number of **rows** |
| `shape[1]` | **Width** = number of **columns** |
| `image_array[row, col]` | Color at that cell — RGB like `[123, 98, 64]` for 3 channels |

**Why 50, 50?** No magic number — just a **demo pixel** that is:

- Not `(0, 0)` (corner pixels are often black borders or odd metadata strips)
- Easy to remember when you re-run the script
- Far enough “into” the image on typical photos (your `dog.jpg` is usually hundreds of pixels tall/wide)

You could use `(100, 200)` or `(0, 0)` for the same lesson; **50** is only a convenient default.

**Why `min(50, shape[0] - 1)`?** If the image is smaller than **51×51**, index `50` would be **out of range**. `min(50, height - 1)` uses **50** when there is room, otherwise the **last valid** row/column index so small test images do not crash.

| Image size | `row, col` without `min` | With `min` |
|------------|--------------------------|------------|
| 200 × 200 | 50, 50 | 50, 50 |
| 30 × 40 | row 50 → **crash** | 29, 39 |

### Example: 200 × 200 image

For a **200 × 200** RGB photo:

```text
image_array.shape  →  (200, 200, 3)
shape[0]             →  200   (height = number of rows)
shape[0] - 1         →  199   (last valid row index; rows are 0 … 199)
shape[1] - 1         →  199   (last valid column index)
```

Indices are **zero-based**: 200 rows means row numbers **0 through 199**, not 1 through 200.

```python
row = min(50, 199)  # → 50
col = min(50, 199)  # → 50
```

So the script still prints pixel **(50, 50)**. The `min(...)` only changes the result when height or width is **50 or less** (then you get the last valid index instead of crashing).

**Print output:** e.g. `Pixel at (50, 50): [123  98  64]` — three `uint8` values (0–255) from Pillow’s **RGB** order. This is the “one cell in the grid” view models use after preprocessing.

---

## Step 3 — Grayscale, resize, crop (still Pillow)

All of these run on the **`image`** object (original RGB load), not on the NumPy copy:

| Call | Effect |
|------|--------|
| `image.convert("L")` | One channel, luminance 0–255 |
| `image.resize((256, 256))` | New size **(width, height)** |
| `image.crop((left, upper, right, lower))` | Rectangle in pixels |

Saved JPEGs prove you can change **pixels on disk** before any neural network runs.

---

## Step 4 — OpenCV load (`cv2`)

```python
opencv_image = cv2.imread(str(IMAGE_PATH))
```

| | Pillow + `np.array` | `cv2.imread` |
|--|---------------------|--------------|
| Channel order | **RGB** | **BGR** |
| Object type | `Image` then `ndarray` | `ndarray` only |
| Path argument | `Path` ok in Pillow | needs `str(...)` for compatibility |

If `imread` fails (bad path, corrupt file), OpenCV returns `None` — the script exits with an error.

Same **shape** `(H, W, C)` as RGB NumPy array; **channel values** for the same pixel would differ unless you convert BGR→RGB (not done in this lab — we only print shape).

See [`theory.md`](./theory.md) §4.3.

---

## Sample output (shape will match your image)

```text
Image format: JPEG
Image dimensions (W, H): (640, 480)
Image mode: RGB
Array shape (H, W, C): (480, 640, 3)
Data type: uint8
Pixel at (50, 50): [123  98  64]
Wrote: .../sample_data/grayscale.jpg
Wrote: .../sample_data/resized.jpg
Wrote: .../sample_data/cropped.jpg
OpenCV shape (H, W, C): (480, 640, 3)
```

---

## Next

[`image_classification.ipynb`](./image_classification.ipynb) — pretrained **ResNet50** on Google Colab (adds **PyTorch**).