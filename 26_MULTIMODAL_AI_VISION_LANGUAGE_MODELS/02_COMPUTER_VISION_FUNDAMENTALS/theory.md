# 26.2 – Computer Vision Fundamentals

(Chapter 26 · Module 02) (Theory)

**Chapter notes** for **Souvik’s** AI learning journey — folder `02_COMPUTER_VISION_FUNDAMENTALS`.

**Prerequisite:** [26.1 – Multimodal AI Fundamentals](../01_MULTIMODAL_AI_FUNDAMENTALS/theory.md).

---

## Index

| # | Topic |
|---|--------|
| 1 | [Directory structure](#1-directory-structure) |
| 2 | [Learning objectives](#2-learning-objectives) |
| 3 | [Introduction to Computer Vision](#3-introduction-to-computer-vision) |
| 4 | [How does a computer represent an image?](#4-how-does-a-computer-represent-an-image) |
| 5 | [Image processing with Python](#5-image-processing-with-python) |
| 6 | [Image classification](#6-image-classification) |
| 7 | [Object detection](#7-object-detection) |
| 8 | [Image classification vs object detection](#8-image-classification-vs-object-detection) |
| 9 | [Important concepts to remember](#9-important-concepts-to-remember) |

---

Awesome! Module **26.1** completed. This module moves into **hands-on computer vision**.

---

## 1. Directory structure

```text
02_COMPUTER_VISION_FUNDAMENTALS/
│
├── theory.md                    ← this file (concepts only)
├── image_basics.py
├── image_basics.md
├── image_classification.ipynb    ← ResNet50 lab (Google Colab)
└── object_detection.ipynb    ← YOLO lab (Google Colab)
```

| Lab | Code | Explanation |
|-----|------|-------------|
| Pixels & preprocessing | [`image_basics.py`](./image_basics.py) | [`image_basics.md`](./image_basics.md) |
| Classification | [`image_classification.ipynb`](./image_classification.ipynb) | Google Colab notebook |
| Detection | [`object_detection.ipynb`](./object_detection.ipynb) | Google Colab notebook |

Shared test image: `../sample_data/dog.jpg`

---

## 2. Learning objectives

By the end of this module, you'll understand how computers interpret images, extract visual information and identify objects.

| Section | Topic | Practical implementation |
| ------- | -------------------------------------------- | ------------------------- |
| 1 | Introduction to Computer Vision | Theory |
| 2 | How computers represent images | `image_basics.py` |
| 3 | Pixels, RGB, BGR and color spaces | `image_basics.py` |
| 4 | Image resizing, cropping and transformations | `image_basics.py` |
| 5 | Image preprocessing | `image_basics.py` |
| 6 | Image classification | `image_classification.ipynb` (Colab) |
| 7 | Object detection | `object_detection.ipynb` (Colab) |
| 8 | Classification vs detection | Theory + comparison |

---

## 3. Introduction to Computer Vision

Computer Vision is a field of Artificial Intelligence that enables computers to interpret and understand visual information.

Humans can look at an image and immediately recognize:

- A car
- A person
- A dog
- A building
- A damaged component

But computers don't inherently understand these objects.

They receive images as numerical data, process that data and use trained machine learning models to identify patterns.

**Example:**

- A **human** sees a dog.
- A **computer** initially sees a collection of pixel values.
- A **computer vision model** learns patterns from training data that help it recognize the dog.

### 3.1 Computer Vision applications

- Face recognition
- Medical image analysis
- Autonomous vehicles
- Industrial quality inspection
- Object tracking
- Surveillance systems
- Document scanning
- Robotics

**Link to topic 26:** These pipelines feed **vision encoders** in multimodal systems ([26.1](../01_MULTIMODAL_AI_FUNDAMENTALS/theory.md)); VLMs add language on top ([26.3](../03_VISION_LANGUAGE_MODELS/) — coming next).

---

## 4. How Does a Computer Represent an Image?

This is a fundamental concept.

A digital image consists of **pixels**.

A **pixel** (picture element) is the smallest addressable unit of a raster image.

For example, a 100 × 100 image contains:

**100 × 100 = 10,000 pixels**

Each pixel contains numerical information representing its color or intensity.

```text
        width
      ┌─────────┐
    h │ ■ ■ ■ ■ │  each ■ = one pixel
    e │ ■ ■ ■ ■ │
    g │ ■ ■ ■ ■ │
    h └─────────┘
        t
```

### 4.1 Grayscale Images

A grayscale image contains **one intensity value** per pixel.

Typically:

- **0** = Black
- **255** = White
- Values between 0 and 255 = Shades of gray

### 4.2 RGB Images

An RGB image contains three color channels:

- **R** = Red
- **G** = Green
- **B** = Blue

Each channel generally contains values between **0** and **255** for an 8-bit image.

For example:

```text
pixel = [255, 0, 0]
```

This represents **pure red** in RGB.

**RGB color examples**

| Color | R | G | B |
| ----- | --- | --- | --- |
| Red | 255 | 0 | 0 |
| Green | 0 | 255 | 0 |
| Blue | 0 | 0 | 255 |

### 4.3 Image as a NumPy Array

A computer can represent an RGB image as a three-dimensional array.

For example:

```python
import numpy as np

image = np.zeros((100, 100, 3), dtype=np.uint8)
print(image.shape)
```

Output:

```text
(100, 100, 3)
```

Explanation:

- **100** = Image height
- **100** = Image width
- **3** = RGB channels

For a grayscale image:

```python
image = np.zeros((100, 100), dtype=np.uint8)
```

Output:

```text
(100, 100)
```

**Important:** **OpenCV** typically uses **BGR** channel ordering by default, whereas **Pillow** generally uses **RGB**.

This difference matters when working with image processing libraries.

---

## 5. Image Processing with Python

Labs use **Pillow** (open, resize, save), **OpenCV** (BGR arrays, detection output), and **NumPy** (pixel arrays).

**Hands-on:** [`image_basics.py`](./image_basics.py) — line-by-line notes in [`image_basics.md`](./image_basics.md).

**Expected learning:** Image processing begins with manipulating **numerical pixel data**, not with an AI model.

```mermaid
flowchart LR
  FILE[Image file] --> PIL[Pillow / OpenCV load]
  PIL --> ARR[NumPy array]
  ARR --> OPS[Resize · crop · grayscale]
  OPS --> OUT[Saved images]
```

---

<a id="6-image-classification"></a>

## 6. Image Classification

Image classification is a computer vision task where a model predicts the **category or class** of an image.

For example:

| Input | Illustrative output |
| ----- | ------------------- |
| Dog photo | Dog — 98% |
| Cat photo | Cat — 97% |

*Illustrative confidence scores, not actual model predictions.*

### 6.1 How image classification works

```text
Input Image
     ↓
Preprocessing (resize · normalize · tensor)
     ↓
Neural Network / CNN  →  extract visual features
     ↓
Classification layer  →  class scores
     ↓
Prediction            →  Dog: 0.98
```

```mermaid
flowchart TB
  IMG[Input image] --> PRE[Preprocessing]
  PRE --> NN[CNN / ViT backbone]
  NN --> HEAD[Classification head]
  HEAD --> PRED[Class probabilities]
```

<a id="62-what-is-a-cnn"></a>

### 6.2 What is a CNN?

**CNN** stands for **Convolutional Neural Network**.

CNNs are neural network architectures commonly used for image processing and computer vision.

They learn visual patterns using **convolutional** operations.

Typical feature-learning progression:

- **Early layers:** Edges and basic patterns.
- **Intermediate layers:** Textures and shapes.
- **Deeper layers:** More complex patterns and object-related features.

A CNN is not the only architecture used for image classification. **Vision Transformers (ViTs)** are another important family we'll encounter in VLMs ([26.3](../03_VISION_LANGUAGE_MODELS/vlm_architecture.md)).

**Hands-on:** pretrained **ResNet50** inference — [`image_classification.ipynb`](./image_classification.ipynb) (Colab; local weights, not an API).

---

## 7. Object Detection

Object detection goes one step beyond image classification.

Instead of simply identifying what an image contains, object detection identifies:

1. What objects are present?
2. Where are those objects located?
3. How many objects are present?

For example, a detection model identifies multiple objects and draws **bounding boxes** around them.

### 7.1 Bounding Boxes

A bounding box is a rectangular region surrounding a detected object.

A common representation is **(x_min, y_min, x_max, y_max)** where:

- **x_min** = Left coordinate
- **y_min** = Top coordinate
- **x_max** = Right coordinate
- **y_max** = Bottom coordinate

Each detected object can also have:

- Class label
- Confidence score
- Bounding box coordinates

```text
┌────────────────────────────┐
│    ┌──────┐                │
│    │ dog  │     ┌────┐      │
│    └──────┘     │cat │      │
│                 └────┘      │
└────────────────────────────┘
```

### 7.2 Popular object detection architectures

| Model | Description |
| ----- | ----------- |
| **YOLO** | Real-time object detection family |
| **Faster R-CNN** | Region-proposal-based object detection |
| **SSD** | Single Shot MultiBox Detector |
| **DETR** | Transformer-based object detection |

We'll use **YOLO** for our practical exercise because it offers a straightforward Python interface.

**Hands-on:** [`object_detection.ipynb`](./object_detection.ipynb) (Colab; YOLO weights download on first run if needed).

---

## 8. Image Classification vs Object Detection

This distinction is particularly important.

**Classification:** *What is in this image?* → (Dog)

**Detection:** *What objects and where?* → (Dog + Cat + locations)

| Feature | Classification | Detection |
| ------------------ | -------------------------- | --------------------------- |
| Identifies objects | Yes | Yes |
| Locates objects | No | Yes |
| Bounding boxes | No | Yes |
| Multiple objects | Usually image-level labels | Individual detections |
| Output | Class probabilities | Labels + boxes + confidence |

```mermaid
flowchart TB
  subgraph clf [Classification]
    I1[One image] --> L1[Single label + scores]
  end
  subgraph det [Detection]
    I2[One image] --> L2[Many boxes + labels + scores]
  end
```

**Three layers to keep straight:** (1) **pixel ops** — `image_basics` · (2) **classification** — `image_classification.ipynb` · (3) **detection** — `object_detection.ipynb` — before VLMs reason in **language** about what pixels mean.

---

## 9. Important Concepts to Remember

| Term | Meaning |
| ---------------- | ----------------------------------------------- |
| Pixel | Smallest addressable image element |
| RGB | Red, Green, Blue color representation |
| BGR | Blue, Green, Red channel ordering (OpenCV default) |
| Grayscale | Single-channel intensity image |
| Tensor | Multidimensional numerical data structure |
| Preprocessing | Preparing images before inference |
| CNN | Convolutional Neural Network |
| Classification | Predicting image categories |
| Object Detection | Identifying and locating objects |
| Bounding Box | Rectangle around a detected object |
| Inference | Running a trained model to generate predictions |

---

**Recommendation:** Don't rush through the practicals. Especially understand the difference between **pixel-level image processing**, **classification** and **object detection**. These are three different layers of computer vision.

**Next: 26.3 – Vision-Language Models (VLMs)**

That's where we'll connect computer vision with language models and start exploring how AI can actually understand what an image **means**, rather than simply identifying objects.

**Theory:** [`../03_VISION_LANGUAGE_MODELS/vlm_architecture.md`](../03_VISION_LANGUAGE_MODELS/vlm_architecture.md)