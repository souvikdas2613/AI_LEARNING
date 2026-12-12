# 26.3 – Vision-Language Models (VLM Architecture)

(Chapter 26 · Module 03) (Theory)

**Chapter notes** for **Souvik’s** AI learning journey — folder `03_VISION_LANGUAGE_MODELS`.

**Prerequisites:**

- **26.1** `01_MULTIMODAL_AI_FUNDAMENTALS/theory.md` — modalities, encoders, embeddings, fusion, VLM overview
- **26.2** `02_COMPUTER_VISION_FUNDAMENTALS/theory.md` — pixels, classification, detection (YOLO), ViT mention

---

<a id="key-terms-at-a-glance"></a>

## Key terms at a glance

Read this table first; sections below go deeper.

| Term | One-line meaning |
|------|------------------|
| **Vision-Language Model (VLM)** | Model that takes **image + text** in and returns **text** (visual reasoning, **Visual Question Answering (VQA)**). |
| **Large Language Model (LLM)** | **Text-in, text-out** language model. The same API model (e.g. **GPT-4o mini**) acts as an LLM when you send **text only**, and as a VLM when you add **images**. |
| **Image encoder** | Neural network: **pixels → visual features** (the vision “brain” inside a VLM). |
| **Preprocessing** | Resize, normalize, tensor layout **before** the encoder runs (not learned semantics yet). |
| **Vector** | Any ordered list of numbers, e.g. `[0.23, -0.78, …]`. |
| **Embedding** | A **learned** vector that encodes meaning for the model (not raw pixels). |
| **Visual embedding** | Embedding produced from an **image** by the image encoder (still a vector). |
| **Text embedding** | Embedding for a **text token** from the language side. |
| **Image patch** | Small tile of the image (e.g. 16×16 pixels) used by **Vision Transformer (ViT)**-style encoders. |
| **Patch embedding** | One vector representing **one patch**. |
| **Visual token** | A visual embedding treated like a **token** in the **Large Language Model (LLM)** sequence (after encoding, often after a projector). |
| **Vision Transformer (ViT)** | Image encoder that uses **patches + transformer** layers (not convolutions). |
| **Vision Transformer path (ViT path)** | Processing route: **patch → patch embedding → transformer** (not an API setting). |
| **Convolutional Neural Network path (CNN path)** | Processing route: **convolutions → feature maps** (e.g. ResNet; no fixed patch grid). |
| **Projector (projection layer)** | Layer that maps vision vectors into the **LLM** embedding space (common in open **Large Language and Vision Assistant (LLaVA)**-style models). |
| **Multimodal fusion** | How vision and text features **combine** inside the model (often **attention**). |
| **Contrastive Language–Image Pre-training (CLIP)** | Separate image and text encoders trained so matching pairs sit near each other in vector space. |

---

## Index

| # | Topic |
|---|--------|
| — | [Key terms at a glance](#key-terms-at-a-glance) |
| 1 | [From YOLO to visual reasoning](#1-from-yolo-to-visual-reasoning) |
| 2 | [What is a Vision-Language Model?](#2-what-is-a-vision-language-model) |
| 3 | [End-to-end VLM pipeline](#3-end-to-end-vlm-pipeline) |
| 4 | [The image encoder](#4-the-image-encoder) |
| 5 | [Image patches and visual tokens](#5-image-patches-and-visual-tokens) |
| 6 | [The text side: tokenization and embeddings](#6-the-text-side-tokenization-and-embeddings) |
| 7 | [Connecting vision and language](#7-connecting-vision-and-language) |
| 8 | [Fusion inside the language model](#8-fusion-inside-the-language-model) |
| 9 | [How a VLM generates an answer](#9-how-a-vlm-generates-an-answer) |
| 10 | [Representative architecture families](#10-representative-architecture-families) |
| 11 | [What we do in this module vs what the API hides](#11-what-we-do-in-this-module-vs-what-the-api-hides) |
| 12 | [Strengths, limits, and failure modes](#12-strengths-limits-and-failure-modes) |
| 13 | [Key takeaways](#13-key-takeaways) |
| 14 | [References and further reading](#14-references-and-further-reading) |

---

Module **26.2** is complete: traditional computer vision, image processing, classification (ResNet), and object detection (YOLO).

Module **26.3** is where **computer vision** and **large language models** meet.

**Learning objective:** understand how an AI model can **see an image**, interpret its contents, and **answer questions in natural language** — not only list object classes or bounding boxes.

---

## 1. From YOLO to visual reasoning

| | Module 26.2 | Module 26.3 |
|---|-------------|-------------|
| Paradigm | Traditional computer vision | Vision + language AI |
| Example task | YOLO object detection | Visual question answering (VQA) |
| Typical output | Classes, boxes, scores | Natural-language answers |
| “Understanding” | *What* and *where* (objects) | *What*, *why*, relationships, scene context |
| User interaction | Fixed model heads | Free-form prompts and questions |

**Example (street scene):**

- **Detection:** person (0.91), car (0.88), traffic light (0.76) + box coordinates.
- **VLM:** “A pedestrian is crossing at a crosswalk while cars wait at a red light; the scene looks like a typical urban intersection.”

Both use visual processing; the VLM adds **language reasoning** on top of visual representations.

---

## 2. What is a Vision-Language Model?

A **Vision-Language Model (VLM)** is a model that jointly processes **images (or video frames)** and **text**, then produces **text** (or sometimes other modalities).

Common capabilities:

- Answer questions about an image (“How many people are wearing helmets?”)
- Describe scenes and relationships (“What is the person on the left doing?”)
- Read text in images (signs, screenshots, slides) when the architecture supports it
- Compare or contrast **multiple** images when the API accepts several inputs

A VLM is **not** a text-only LLM with a filename in the prompt. It needs a path from **pixels → numerical visual representations → shared reasoning with text**. That pattern is the same one sketched in **26.1** (`01_MULTIMODAL_AI_FUNDAMENTALS/theory.md`, **Section 3.4 — End-to-end flow (vision + language)**).

| Capability | Text-only LLM | VLM |
|------------|---------------|-----|
| Text understanding | Yes | Yes |
| Direct image input | No (without tools) | Yes |
| Visual question answering | No | Yes |
| Scene-level reasoning | No | Often |
| Precise per-pixel localization | No | Usually weaker than dedicated detectors |

**26.1** (`01_MULTIMODAL_AI_FUNDAMENTALS/theory.md`, **Section 5 — What are Vision-Language Models?**) has a short VLM vs text-only LLM table and a first list of example models; **Section 10 below** expands open-source and API-hosted families in more detail.

---

## 3. End-to-end VLM pipeline

Most production VLMs follow the same **story**, even when internal wiring differs.

```text
1. Image input        → user provides image(s) + text prompt
2. Image encoder      → pixels → visual features / visual tokens
3. Visual representation → embeddings aligned (or injected) for the LM
4. Language model     → joint attention over text + visual information
5. Output             → generated natural-language response
```

```mermaid
flowchart LR
  IMG[Image input] --> ENC[Image encoder]
  ENC --> VIS[Visual tokens / embeddings]
  PROMPT[Text prompt] --> TOK[Text tokenizer]
  VIS --> LM[Language model]
  TOK --> LM
  LM --> OUT[Text answer]
```

**Mental model:** treat visual tokens like **extra words** the LM can attend to — except those “words” were derived from patches of the image, not from a vocabulary lookup.

---

## 4. The image encoder

The **image encoder** is one of the most important parts of a VLM.

When you send a JPG or PNG to a model such as **GPT-4o mini**, the API does not “see” the file the way you do. It needs a neural network that turns **pixels** into **numbers** the rest of the stack can process. That network is the **image encoder**.

### 4.1 What is an image encoder?

An **image encoder** takes an image as input and outputs **visual embeddings** (also called **visual features**): numerical vectors that summarize what appears in the picture.

**Human vs model (same photo):**

Suppose the image is `../sample_data/dog.jpg` — a dog on grass outdoors.

You instantly notice: a dog, golden fur, green grass, outdoor scene.

The model only receives **pixel values** (for example RGB triplets per cell). The encoder learns layers of patterns so those numbers become features that can represent fur, grass, shapes, and layout — without anyone hand-labeling each dimension as `dog` or `tree`.

```text
Photograph (JPG/PNG)
        │
        ▼
   Pixel array          ← what the computer stores
        │
        ▼
  Image encoder         ← trained neural network
        │
        ▼
  Visual embeddings     ← vectors the language side can use
```

### 4.2 How an image encoder works (pipeline)

End-to-end processing inside a typical encoder:

```text
Input image          JPG / PNG pixel data
       ↓
Image preprocessing  resize · normalize · tensor layout
       ↓
Patch / conv processing   patches (ViT) or conv feature maps (CNN)
       ↓
Neural network       edges → textures → parts → semantics
       ↓
Visual embeddings    numerical representation(s)
```

```mermaid
flowchart TB
  IN[Input image] --> PRE[Preprocessing]
  PRE --> REG[Patches or convolutions]
  REG --> NN[Encoder backbone]
  NN --> EMB[Visual embeddings]
```

### 4.3 Step 1 — Image preprocessing

Real photos vary in size and format. Before the backbone runs:

- **Resize** (or crop) to a resolution the model expects (for example 224×224, or larger in modern VLMs).
- **Normalize** pixel values (often scale RGB to a standard range).
- **Layout** as a tensor: height × width × channels (usually **3** for RGB).

Example: a 4000×3000 phone photo might be downscaled so the encoder sees a fixed grid — same idea as ResNet preprocessing in **26.2**, even when OpenAI does this step on their servers for API calls.

API **detail** settings (low vs high) change how much resolution is preserved — you will set that in `image_input_pipeline.py`.

### 4.4 Step 2 — Image patches (ViT-style encoders)

Many VLMs use a **Vision Transformer (ViT)** encoder. Instead of treating the whole bitmap as one blob, the resized image is cut into a grid of **patches**.

Example:

- Image size: **224 × 224**
- Patch size: **16 × 16**
- Patches per side: 224 ÷ 16 = **14**
- Total patches: 14 × 14 = **196**

Each patch is flattened and projected to a **patch embedding** (a vector). Positional encoding tells the model where each patch lived in the grid.

```text
┌──┬──┬──┬──┐
│P1│P2│P3│..│   196 patches → 196 vectors (for 224² / 16²)
├──┼──┼──┼──┤
│..│..│..│..│
└──┴──┴──┴──┘
```

**Important:** this is the **ViT path** — meaning the **patch → patch embedding → transformer** pipeline (Steps in **4.4**), not a separate product name. **CNN** encoders (for example ResNet) follow a different **CNN path**: sliding convolutions and feature maps, not fixed 16×16 patch tokens. Both paths output visual features for a VLM; only the internal mechanics differ. **26.2** Section 6.2 explains CNNs; VLMs often pair a ViT or CNN backbone with an LLM.

Further reading: [How Vision Transformers work (intuitive overview)](https://medium.com/@sumanthvinnu14/how-vision-transformers-work-an-intuitive-visual-deep-dive-0575ae7d6c61).

### 4.5 Step 3 — Feature extraction

Inside the encoder, depth builds **hierarchy** (exact layer names vary by architecture):

| Level | Examples of what layers tend to capture |
|-------|----------------------------------------|
| **Low-level** | Edges, lines, corners, color blobs |
| **Mid-level** | Textures, contours, parts (ear, wheel, window) |
| **High-level** | Object-like regions, scene layout, semantic cues |

You do not program these levels by hand; they emerge from training on millions of images (and, in multimodal setups, image–text pairs).

### 4.6 Step 4 — Visual embeddings

The encoder outputs vectors — one per patch or per spatial location, or sometimes a pooled “whole image” vector depending on design.

Conceptual example (illustrative dimensions):

```text
visual_embedding = [ 0.234, -0.781, 0.452, 0.918, -0.125, ... ]
```

These numbers are **not** manually assigned labels like `dog` or `grass`. They are **learned** features. The **language model** (and any **projection layer**) learns how to interpret them when answering your prompt.

### 4.7 What happens after image encoding?

An image encoder by itself does not chat. In a VLM:

1. **Image encoder** → visual features.
2. **Projector / adapter** (in many open models) or **internal fusion** (in native multimodal APIs) → features compatible with the language model.
3. **Language model** → reads your text **together with** those visual features.
4. **Output** → natural-language answer.

Variants use cross-attention, prefixed visual tokens, or other fusion patterns — **Section 7** covers bridging vision and language in more depth.

### 4.8 Image encoder vs text encoder

| | Image encoder | Text encoder |
|---|---------------|--------------|
| Input | Pixels / image tensor | Tokens / text |
| Processes | Spatial visual patterns | Language and syntax |
| Output | Visual embeddings | Text embeddings |

In **CLIP**, two separate encoders train together: a photo and its caption should land near each other in embedding space. That powers matching and zero-shot labels; conversational VQA usually adds an **LLM** on top.

Chat-style **GPT-4o mini** uses a single multimodal stack in practice, but the **idea** remains: one path for vision, one for text, then shared reasoning.

### 4.9 CNN vs ViT — two encoder families to remember

| Family | Mechanism | Typical use in VLMs |
|--------|-----------|---------------------|
| **CNN** (ResNet, ConvNeXt, …) | Convolutional filters over the image | Older and efficient backbones; **26.2** ResNet lab |
| **ViT** | Patch embeddings + transformer blocks | Very common in modern VLMs (LLaVA, many APIs) |
| **Hybrid** | CNN stem + transformer | Balance speed and accuracy |

Encoders are almost always **pretrained** (ImageNet, web images, image–text pairs). Application work **reuses** weights — or, with OpenAI, reuses the hosted encoder you never download.

### 4.10 OpenAI API — you do not run their image encoder

When you call the API with text plus `input_image`, you send bytes or a data URL. OpenAI runs preprocessing, visual encoding, and multimodal reasoning **internally**. Ordinary Responses / Chat Completions calls do **not** return raw encoder embedding vectors.

We study the encoder **conceptually** in this file; `image_input_pipeline.py` only implements **your** side (load, resize if needed, Base64, request). Do not claim local Python “is” OpenAI’s encoder unless you load the same open weights yourself.

### 4.11 Warm-up exercise — pixels to tensors (not learned embeddings)

This uses NumPy and Pillow only. It mirrors **Step 1** (preprocessing). It does **not** produce trained visual embeddings — that requires a **trained** encoder (ViT/CNN weights).

```python
from PIL import Image
import numpy as np

image = Image.open("../sample_data/dog.jpg").convert("RGB")
image = image.resize((224, 224))
image_array = np.array(image)
normalized = image_array / 255.0

print("Image shape:", image_array.shape)
print("Normalized shape:", normalized.shape)
print("Sample pixel (RGB):", normalized[0, 0])
```

Expected shape line: `(224, 224, 3)`. You have prepared numeric input a neural network could consume; the next step in a real VLM would be the **encoder forward pass**.

### 4.12 Image encoder — terms to remember

| Term | Meaning |
|------|---------|
| Image encoder | Neural network that maps images to feature vectors |
| Image patch | Small tile of the image (ViT) |
| Patch embedding | Vector for one patch |
| Feature extraction | Learning visual patterns layer by layer |
| Visual embedding | Numeric summary of visual content |
| Projection layer | Maps vision features into LLM-compatible space |
| Vision Transformer (ViT) | Patch-based transformer encoder |
| CNN | Convolution-based encoder (ResNet-style) |

**Next depth:** compare **CNN (ResNet)** and **ViT** diagrams side by side once — most VLM architecture clicks after that. **Section 5** explains how those embeddings become **visual tokens** inside the language model.

---

## 5. Image patches and visual tokens

Section **4** described how encoders build features. In LLM-centric VLMs, many of those vectors enter the language model as **visual tokens**.

### 5.1 Visual tokens (naming)

- **Text token:** subword from a vocabulary embedding table.
- **Visual token:** vector from the vision encoder (often after a **projector**) that the LM attends to like another position in the sequence.

More patches → more visual tokens → more context and compute, but often better small details (fine print, distant objects).

### 5.2 Visual embeddings vs aligned spaces

An **embedding** is a numeric representation of meaning (**26.1**, Section 3.3 — What are Embeddings?).

- Vision-only vectors may live in a dedicated vision space.
- **CLIP-style** training aligns image and text in one space for similarity search.
- Many chat VLMs instead **project** vision features into the **LLM’s** embedding space rather than sharing one CLIP space end-to-end.

### 5.3 Visual embedding vs vector embedding (same math, different source)

People use **embedding** and **vector** interchangeably in ML notes. Precision:

| Term | Meaning |
|------|---------|
| **Vector** | Any ordered list of numbers, for example `[0.23, -0.78, 0.45, …]` |
| **Embedding** | A **vector that encodes meaning** for a model — usually **learned**, not hand-written |
| **Visual embedding** | An embedding whose input was **image data** (pixels → encoder → vector) |
| **Text embedding** | An embedding whose input was **text** (token → lookup / encoder → vector) |

So a **visual embedding is a vector embedding**. The word **visual** tells you **where it came from** (the image encoder), not a different data type.

```text
Raw pixels          →  not an embedding yet (millions of numbers, no learned semantics)
Normalized tensor   →  still preprocessing (Section 4.3 warm-up)
Encoder output      →  visual embedding(s)  ← learned feature vector(s)

Word "dog" token    →  text embedding       ← another learned vector, different pipeline
```

**Common confusions:**

1. **One vector vs many** — A ViT may output **196 patch embeddings** (one vector per patch) plus sometimes a summary. Each is still a visual embedding.
2. **Dimension** — Text token embeddings might be 3072-D; a vision patch might be 768-D. Both are vectors; sizes differ by model.
3. **Same space?** — Text and visual vectors are **not** automatically comparable until training aligns them (CLIP) or a **projector** maps vision into the LLM’s text embedding space (LLaVA-style).
4. **“Vector database” RAG** — You store **text embeddings** of documents. A **visual embedding** from a photo is the same *kind* of object (a float vector) but encodes **sight**, not language — you would not mix them in one index without a model designed for that.

**Rule of thumb:** say **embedding** when you mean *learned semantic representation*; say **visual** or **text** when you mean *which encoder produced it*.

---

## 6. The text side: tokenization and embeddings

The **text encoder** path in chat-style VLMs is usually the same as in text LLMs:

1. **Tokenize** the user prompt (and system instructions) into subword IDs.
2. Look up **token embeddings**.
3. Feed the sequence into the **same transformer stack** that will also consume visual tokens (or cross-attend to them).

There is often no separate “BERT-style” text encoder in decoder-only VLMs — the **LLM itself** is the text encoder and the generator.

**Implication for you as a developer:** prompting matters. Questions like “What objects are visible?” vs “List object classes only, comma-separated” change behavior without retraining anything.

---

## 7. Connecting vision and language

Raw image features and text token embeddings usually do not start in the same vector space. Architectures **bridge** them.

### 7.1 Contrastive alignment (CLIP-style)

**CLIP** trains separate image and text encoders so matching pairs are pulled together and non-matching pairs are pushed apart.

| Piece | Role |
|-------|------|
| Image encoder | Image → vector |
| Text encoder | Caption → vector |
| Training objective | Similarity of true pairs ↑ |

Use cases: zero-shot classification (“does this image match the text label?”), retrieval, semantic search. Full conversational VQA often needs an **LLM** on top, not CLIP alone.

### 7.2 Projector / adapter (LLaVA-style pattern)

A very common open-source pattern:

| Piece | Role |
|-------|------|
| Frozen (or lightly tuned) **vision encoder** | Patches → visual features |
| **Linear or MLP projector** | Vision dim → LLM hidden dim |
| **LLM** | Causal modeling over interleaved or prefixed visual + text tokens |

This matches the diagram in **26.1**, Section 4.5 (encoder → LLM pattern).

### 7.3 Native multimodal training

Some closed models (e.g. GPT-4o class, Gemini class) are trained with **multimodal data from the start** — vision and language share deeper layers rather than only bolting a projector onto a frozen LLM. Public details are limited; externally you still see the same **image + text in, text out** interface.

---

## 8. Fusion inside the language model

**26.1**, Section 4 (Multimodal Fusion Techniques) defines early, late, and intermediate fusion. In modern VLMs, **intermediate** interaction is the norm:

- **Self-attention** over a concatenated sequence `[visual tokens … text tokens …]`, or
- **Cross-attention** where text layers attend to visual features, or
- Mixtures (e.g. vision in prefix, text follows autoregressively)

```mermaid
flowchart TB
  subgraph vis [Vision branch]
    P[Patches] --> VE[Vision encoder]
    VE --> VT[Visual tokens]
  end
  subgraph lang [Language branch]
    T[Prompt text] --> TE[Token embeddings]
  end
  VT --> FUSE[Transformer layers / attention]
  TE --> FUSE
  FUSE --> DEC[Next-token prediction]
```

**Intuition:** when you ask “Is anything unusual?”, the LM can relate your **word unusual** to visual tokens that encode layout, objects, and context — not merely to a fixed list of YOLO classes.

---

## 9. How a VLM generates an answer

Decoder-only VLMs typically answer the same way text LLMs **generate** chat replies:

1. Build context: system + user message, including processed **image(s)** and **question**.
2. Run forward passes through the multimodal transformer.
3. Predict the **next token** distribution; sample or take argmax.
4. Append token; repeat until stop token or max length.

```text
Prompt:  [VISUAL TOKENS] + "What is happening in this scene?"
Step 1:  predict "A"
Step 2:  predict " pedestrian"
...
Final:   "A pedestrian is crossing the street while ..."
```

**Properties you already know from LLM chapters** still apply:

- **Temperature** and sampling affect creativity vs determinism.
- **Hallucination:** fluent text that is not faithful to the image.
- **Context limits:** many images or very high resolution can hit token/budget limits.

VLMs add **visual grounding** pressure: good answers should be **consistent with pixels**, but models are not guaranteed to be correct.

---

## 10. Representative architecture families

High-level map (not every product fits one box):

| Family | Representative names | Typical pattern |
|--------|----------------------|-----------------|
| Contrastive dual encoders | CLIP, SigLIP | Image/text embeddings aligned; retrieval & zero-shot |
| Vision encoder + LLM | LLaVA, Qwen-VL, many open weights | Projector + causal LLM; fine-tuned for chat/VQA |
| Native multimodal APIs | GPT-4o, Gemini | Unified training; access via API |
| Detection + language (tooling) | GLIP, grounding models | Strong localization; may pair with LLM pipelines |

Names change quickly; the **pattern** (encoder + projector + LLM, or native multimodal API) matters more than memorizing every release. Use the tables below as a **mental map**, not a shopping list.

### 10.1 Open-source VLMs (weights you can run or fine-tune)

These models publish **checkpoints** (often on Hugging Face). You host them yourself (GPU), use Ollama/LM Studio for some variants, or run via a cloud that loads open weights.

| Model family | Typical org / community | What it is good for |
|--------------|---------------------------|---------------------|
| **LLaVA** (1.5, 1.6, NeXT, …) | Academic + community forks | Classic **vision encoder + projector + LLM**; strong for learning how VLMs are built |
| **Qwen-VL** / **Qwen2-VL** / **Qwen2.5-VL** | Alibaba | Document images, multi-image chat, strong open VLM line |
| **InternVL** (2.x, 3.x) | OpenGVLab | General VQA; often competitive on benchmarks |
| **Idefics** / **Idefics2** / **Idefics3** | Hugging Face | Image + text in one conversational stack |
| **Phi-3-vision** / **Phi-4-multimodal** | Microsoft | Smaller models; useful on limited GPU |
| **CogVLM** / **CogVLM2** | Zhipu | Chinese + English VQA and grounding |
| **MiniCPM-V** | OpenBMB | Efficient small VLMs for edge / laptop-class GPUs |
| **Molmo** | Allen AI | Open weights with emphasis on transparent training details |
| **PaliGemma** / **Gemma 3** (multimodal) | Google (open weights) | Compact Google-originated vision-language checkpoints |
| **CLIP** / **SigLIP** / **OpenCLIP** | OpenAI / Google / community | Not full chat VLMs — **image–text alignment** for search and zero-shot labels |

**Contrastive-only vs chat VLMs:** CLIP-style models align image and text vectors; they do not replace a conversational VLM for free-form Q&A unless you add an LLM or retrieval layer on top.

### 10.2 Proprietary / hosted VLMs (API or product)

Weights are **not** public. You send image + text to an API or use a vendor app (ChatGPT, Gemini app, etc.). This module’s labs use **OpenAI**; the same ideas apply to other hosts.

| Provider | Example model / product names | Access pattern |
|----------|------------------------------|----------------|
| **OpenAI** | **GPT-4o**, **GPT-4o mini**, **GPT-4 Turbo** (vision), newer **o**-family models where vision is supported | [OpenAI API](https://developers.openai.com/api/docs/guides/images-vision) · ChatGPT |
| **Google** | **Gemini** family (e.g. **Gemini 1.5 Pro/Flash**, **Gemini 2.x**), legacy **Bard** (replaced by Gemini) | [Google AI Studio](https://aistudio.google.com/) · Gemini API · Vertex AI |
| **Anthropic** | **Claude 3** / **3.5** / **3.7** / **4** (vision-capable Sonnet, Opus, Haiku tiers) | Claude API · claude.ai |
| **Microsoft** | **GPT-4o** via **Azure OpenAI**; some **Phi** multimodal via Azure / local open weights | Azure AI Foundry |
| **Amazon** | **Amazon Nova** (Pro / Lite / Micro with image understanding) | Amazon Bedrock |
| **Meta** | **Llama** multimodal variants when released for API partners; **Llama-Vision** open checkpoints for self-host | Partner APIs or self-host open weights |
| **Mistral** | **Pixtral** (e.g. Pixtral Large / 12B) | Mistral API or open Pixtral weights depending on release |

**OpenAI vs Google (intuition):**

- **OpenAI (GPT-4o class):** one multimodal chat model for text, images, and (on some SKUs) audio; strong default for API tutorials.
- **Google (Gemini class):** native multimodal line with long-context and multi-image workflows; common in Google Cloud and AI Studio.

Both are **proprietary stacks** — you learn architecture from docs and behavior, not from reading their full training code.

### 10.3 Open vs proprietary (quick comparison)

| | Open-source VLM | Proprietary API VLM |
|---|-----------------|---------------------|
| Weights | Downloadable (license permitting) | Hidden |
| Cost | Your GPU / cloud compute | Per-token or subscription |
| Privacy | Data stays on your infra if self-hosted | Data handled under provider policy |
| Best for | Fine-tuning, air-gapped labs, research | Fast product prototypes, latest closed models |
| This module | Concepts apply to both | **Hands-on** via OpenAI vision API |

### 10.4 Is GPT-4o mini an LLM or a VLM?

**Both** — depending on what you send. It is not “VLM instead of LLM.”

**GPT-4o mini** is in the **GPT-4o** family: a **multimodal** model (language core plus a vision path inside the same API model). Most of your existing projects likely call it with **text only**; module **26.3** adds **images** to the same model id (for example `gpt-4o-mini`).

| What you send | What you are using |
|---------------|-------------------|
| **Text only** | A **text LLM** — chat, code, RAG, agents, summarization |
| **Text + image(s)** | A **VLM** — describe the scene, VQA, read screenshots, compare images |

Same endpoint and model name; **modalities are in the request payload**, not a separate product SKU.

**Vocabulary (keep these straight):**

- **LLM** — understands and generates **text**.
- **VLM** — **vision + language**: image encoder → visual tokens → shared transformer-style stack → **text** output.
- **GPT-4o mini** — when you only send text, saying “my LLM” is correct; when you attach images per [OpenAI – Images and vision](https://developers.openai.com/api/docs/guides/images-vision), saying “my VLM” is correct too.

It is **not** a vision-only model (CLIP-style alignment without chat). It is **not** a legacy text-only model (for example old **GPT-3.5** without vision). One model; **LLM mode** vs **VLM mode** is your API message shape.

**This module:** you do not need a new model — reuse **GPT-4o mini** from your other projects. Labs switch from LLM mode to VLM mode by adding image content blocks to the user message. Use a larger sibling (for example **GPT-4o**) only if you need stronger vision quality or other limits; the architecture story is the same.

We study **concepts** here and practice via **OpenAI’s vision API** in the next files. Open documentation: [OpenAI – Images and vision](https://developers.openai.com/api/docs/guides/images-vision).

Architecture survey diagrams (useful alongside this note):

- [Review of LLM/VLM architectures, fine-tuning, and PEFT (OpenAI static diagram)](https://images.openai.com/static-rsc-4/Kzm_cPH4OJwaMRyLuq9c36BimBkBxgl0wWF-lXTFo_CcjM2PZnTsoEOS-wsUS28WKDk5_DiKwjsPWWk2P03ha4jpjEvLiofBTeGP5JLnbdLPbL6QAupXROCjZRZ_IIViSBg99oK8ocOfl6S9O8fpkYep1r2AWnbCnXAoqZNiYVk?purpose=inline)
- [VLM architecture notes (changyulee.oopy.io)](https://changyulee.oopy.io/2b4d939a-b8c2-8016-8013-c43b696f046a)

---

## 11. What we do in this module vs what the API hides

| Layer | You learn / implement | Hosted OpenAI vision |
|-------|----------------------|----------------------|
| Theory | Encoders, patches, fusion, generation | Same concepts apply internally |
| Image load & encode | Pillow, Base64, request payload | Server runs proprietary encoder |
| Weights & patches | Not on your machine | Opaque model version |
| Prompting & VQA | Yes — core skill | Yes |

**Deliberate choice:** we do **not** pretend to implement OpenAI’s image encoder locally. `image_input_pipeline.py` shows the **boundary** between your code and the model — exactly where most production apps live.

---

## 12. Strengths, limits, and failure modes

**Strengths**

- Flexible natural-language interfaces over images
- Scene-level and relational questions (“Why might this be unsafe?”)
- Rapid prototyping without training CV models

**Limits**

- Weaker than dedicated detectors for **exact** boxes and counts on hard scenes
- Sensitive to resolution, cropping, and compression
- Can **hallucinate** objects or facts not supported by the image
- Ambiguous questions → ambiguous answers (same as pure LLMs)

**Practical mitigations** (for later labs)

- Ask structured sub-questions instead of one vague prompt
- Use higher detail when reading small text or distant objects
- Cross-check critical facts with human review or dedicated CV tools

---

## 13. Key takeaways

1. A **VLM** combines **visual encoding** with **language modeling** to produce text about images.
2. **Image encoders** (CNN or ViT) produce **patch- or region-level** features, often serialized as **visual tokens**.
3. **Alignment** happens via contrastive training (CLIP), a **projector** into an LLM, and/or **native multimodal** training.
4. **Fusion** is mostly **inside transformer layers** via attention — not a simple late merge of labels.
5. Answers are **generated token-by-token**, like chat LLMs, with the same hallucination and prompting concerns.
6. Module **26.2** answers *what/where* with boxes; module **26.3** answers *what it means* in language.
7. Our labs focus on the **API boundary** (image in, answer out) while this document explains the **internal logic** you would see in open-weight designs.
8. **Open** families (LLaVA, Qwen-VL, InternVL, …) vs **hosted** lines (**GPT-4o**, **Gemini**, **Claude**) differ in access and licensing, not in the core idea of visual tokens + language generation.
9. **GPT-4o mini** stays your default model: **text-only requests = LLM**; **text + images = VLM** (see **Section 10.4** above).

---

## 14. References and further reading

- **26.1** — `../01_MULTIMODAL_AI_FUNDAMENTALS/theory.md`
- **26.2** — `../02_COMPUTER_VISION_FUNDAMENTALS/theory.md`
- [OpenAI – Images and vision](https://developers.openai.com/api/docs/guides/images-vision)
- [LLM/VLM architecture overview (diagram)](https://images.openai.com/static-rsc-4/Kzm_cPH4OJwaMRyLuq9c36BimBkBxgl0wWF-lXTFo_CcjM2PZnTsoEOS-wsUS28WKDk5_DiKwjsPWWk2P03ha4jpjEvLiofBTeGP5JLnbdLPbL6QAupXROCjZRZ_IIViSBg99oK8ocOfl6S9O8fpkYep1r2AWnbCnXAoqZNiYVk?purpose=inline)
- [VLM notes – changyulee.oopy.io](https://changyulee.oopy.io/2b4d939a-b8c2-8016-8013-c43b696f046a)
- [How Vision Transformers work (Medium)](https://medium.com/@sumanthvinnu14/how-vision-transformers-work-an-intuitive-visual-deep-dive-0575ae7d6c61)
- [Text and images in a shared representation space (Medium)](https://medium.com/ai-mindset/the-hidden-unity-of-ai-how-text-and-images-share-the-same-brain-a41b092ad243)

**Next (hands-on):**

| Order | Script | Notes |
|-------|--------|--------|
| 1 | [`image_input_pipeline.py`](./image_input_pipeline.py) | [`image_input_pipeline.md`](./image_input_pipeline.md) — Pillow, Base64, `detail` low/high |
| 2 | [`visual_question_answering.py`](./visual_question_answering.py) | VQA prompts — objects, scene, relationships, unusual |

Runs on your laptop via API — **no local vision weights**.