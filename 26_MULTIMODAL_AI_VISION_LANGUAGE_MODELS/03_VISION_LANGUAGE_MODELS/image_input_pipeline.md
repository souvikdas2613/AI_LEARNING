# `image_input_pipeline.py` — explained

Notes for [`image_input_pipeline.py`](./image_input_pipeline.py). Theory: [`vlm_architecture.md`](./vlm_architecture.md) (Section 4 — image encoder, preprocessing, API boundary).

**26.3.2** — your side of the **Vision-Language Model (VLM)** pipeline: load image → numeric preview → Base64 data URL → **GPT-4o mini** with an image attached (**VLM mode**, not text-only **Large Language Model (LLM)** mode).

---

## Requirements

```bash
pip install openai pillow python-dotenv numpy
```

| Library | Role in this script |
|---------|---------------------|
| **openai** | `client.chat.completions.create` with `image_url` content |
| **pillow** | `Image.open`, RGB convert, resize |
| **python-dotenv** | Load `OPENAI_API_KEY` from `.env` on your laptop |
| **numpy** | Show `(H, W, C)` shape and normalized sample pixels (same idea as Section 4 warm-up in theory) |

No PyTorch, GPU, or local vision weights — OpenAI runs the **image encoder** on their servers.

---

## How to run

Test image: `../sample_data/dog.jpg` (chapter-26 shared folder).

Set `OPENAI_API_KEY` in `.env` (same as your other projects).

```bash
python image_input_pipeline.py
```

Uses a few API tokens per run (two vision calls: `detail=low` and `detail=high`).

---

## What this script does (pipeline)

```text
dog.jpg on disk
    → Pillow: RGB, resize 512×512
    → NumPy: shape + sample normalized pixel (education only)
    → JPEG bytes in memory → Base64 → data:image/jpeg;base64,...
    → OpenAI Chat Completions: text prompt + image_url
    → printed description (low detail, then high detail)
```

```mermaid
flowchart LR
  FILE[dog.jpg] --> PIL[Pillow load / resize]
  PIL --> NP[NumPy preview]
  PIL --> B64[Base64 data URL]
  B64 --> API[GPT-4o mini API]
  TXT[Text prompt] --> API
  API --> OUT[Terminal output]
```

---

## Code map

One straight script — read top to bottom:

1. **Settings** — `MODEL`, `IMAGE_PATH`, `RESIZE`
2. **`.env` + file checks**
3. **Pillow load** + NumPy printout
4. **`BytesIO` + Base64** → `data_url` string
5. **`for detail in ("low", "high")`** — same `client.chat.completions.create(...)` with text + `image_url`

No helper functions and no `main()` — running the file runs the pipeline.

---

## Step-by-step (what each print means)

1. **Model / Image** — confirms model id and file path.
2. **Pillow size (W×H)** — width × height after resize (512, 512).
3. **NumPy shape (H, W, C)** — rows, columns, 3 RGB channels. Not a **visual embedding** yet — just pixels ÷ 255 for intuition.
4. **Base64 length** — size of the encoded payload sent inside the HTTP request (varies with image content and JPEG compression).
5. **`detail=low` / `detail=high`** — same prompt, different vision processing budgets on OpenAI’s side. Answers are often similar on simple photos; differences show up more on fine text or crowded scenes.

Message shape that flips the model into VLM mode:

```text
content: [
  { "type": "text", "text": "<your question>" },
  { "type": "image_url", "image_url": { "url": "<data URL>", "detail": "low|high|auto" } }
]
```

---

## Sample output (laptop run)

Recorded from `python image_input_pipeline.py` with `../sample_data/dog.jpg` and `gpt-4o-mini`:

```text
Model: gpt-4o-mini
Image: /home/soudas/PERSONAL/AI_LEARNING/AI_LEARNING/26_MULTIMODAL_AI_VISION_LANGUAGE_MODELS/sample_data/dog.jpg
Pillow size (W×H): (512, 512)
NumPy shape (H, W, C): (512, 512, 3)
Sample normalized RGB: [0.18823529 0.30196078 0.21568627]
Base64 length (chars): 24632

--- detail=low ---
- A fluffy golden retriever puppy lounging in green grass.
- The puppy has a joyful expression, with its mouth slightly open.
- Soft, light-colored fur contrasts nicely with the lush background.

--- detail=high ---
- A young golden retriever puppy lying happily in green grass.
- The puppy has a soft, fluffy coat and a joyful expression.
- The background features a blurred natural setting, emphasizing the puppy.
```

Your exact paths and Base64 length may differ slightly if you change resize or JPEG quality; descriptions will vary run to run (sampling).

---

## What you did **not** do locally

- Train or run OpenAI’s **Vision Transformer** / **Convolutional Neural Network** image encoder.
- Receive raw **visual embedding** vectors back from the API (only the final text answer).

That matches the design in `vlm_architecture.md` Section 11: learn the architecture in theory; implement the **API boundary** in code.

---

## Next

- **26.3.3:** [`visual_question_answering.py`](./visual_question_answering.py) — structured questions (objects, scene, relationships, unusual).
- Same idea as this file (inline Base64 + API loop); copy-paste friendly if you merge them later.