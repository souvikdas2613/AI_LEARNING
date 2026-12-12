# What is SOMA AI carbon footprint (SAEF)?

**SOMA AI (official):** [https://somaai.earth/](https://somaai.earth/)

**Chapter notes** for **Souvik’s** AI learning journey (folder `24_SOMA_AI_CARBON_FOOTPRINT`).

When you call ChatGPT, Granite, or any cloud LLM API, the provider runs **servers** that use **electricity**. That electricity (and the hardware behind it) has a **greenhouse-gas impact**. People often summarize that as **carbon footprint**, measured in **CO₂e** — *carbon dioxide equivalent* (a single number that compares different greenhouse gases).

**SOMA AI** publishes open **emission factors** called **SAEF** (*SOMA AI Emission Factors*). SAEF helps you turn **API token counts** into **estimated kg CO₂e** — useful for learning, comparisons, and sustainability reporting — with clear math and documented assumptions.

**Important mindset:** these are **estimates from published models**, not a meter on your exact API call. Same honesty as “approximate $ cost from tokens × price per million.”

Official walkthrough: [What is the formula to estimate CO₂e from LLM API token usage?](https://somaai.earth/ai-footprint/how-to/llm-token-co2e-formula)  
Methodology (full method): [SOMA AI methodology](https://somaai.earth/ai-footprint/methodology)  
Calculator (optional): [app.somaai.earth](https://app.somaai.earth/)

Source conversation (RAG + energy angle): [ChatGPT share](https://chatgpt.com/s/t_6b1cdf6e2468819181b01b36a7d7d339)

---

## Index

| # | Topic |
|---|--------|
| 1 | [The problem in one sentence](#1-the-problem-in-one-sentence) |
| 2 | [Words you need](#2-words-you-need) |
| 3 | [What SOMA AI and SAEF are](#3-what-soma-ai-and-saef-are) |
| 4 | [Why tokens are the starting point](#4-why-tokens-are-the-starting-point) |
| 5 | [The idea behind the formula](#5-the-idea-behind-the-formula) |
| 6 | [The easy one-line version](#6-the-easy-one-line-version) |
| 7 | [A tiny worked example](#7-a-tiny-worked-example) |
| 8 | [What changes the number a lot](#8-what-changes-the-number-a-lot) |
| 9 | [Common mistakes](#9-common-mistakes) |
| 10 | [How this connects to your LLM comparison project](#10-how-this-connects-to-your-llm-comparison-project) |
| 11 | [RAG pipelines — what SOMA covers (and what it does not)](#11-rag-pipelines--what-soma-covers-and-what-it-does-not) |
| 12 | [Energy-aware RAG — experiment idea](#12-energy-aware-rag--experiment-idea) |
| 13 | [What to read next](#13-what-to-read-next) |

---

## 1. The problem in one sentence

> **You used the API and got `usage` token counts — how much CO₂e might that represent, if you state your assumptions?**

SOMA AI answers that with a **versioned factor table** (model **class** × **region**) plus a fuller formula when you split input vs output tokens.

---

## 2. Words you need

| Word | Simple meaning |
|------|----------------|
| **CO₂e** | “Carbon dioxide equivalent” — one scale for climate impact. |
| **Carbon footprint** | Lay term for GHG impact of an activity (here: running inference). |
| **Inference** | Using an already-trained model to generate an answer (what APIs do). |
| **Token** | Text chunks the model bills/counts; APIs return `prompt_tokens` and `completion_tokens`. |
| **Grid intensity** | How “dirty” electricity is in a region (kg CO₂e per kWh). Sweden ≠ US East. |
| **PUE** | Data-center overhead — cooling, power loss; not every watt hits the GPU directly. |
| **Emission factor** | A published number that converts activity (e.g. tokens) into estimated CO₂e. |
| **SAEF** | SOMA’s dataset of those factors for AI workloads (by class, region, modality). |
| **Model class** | Size band in SAEF (small / mid / large), not necessarily your exact model name. |

If tokens are new, read [`3_LLMs_and_TOKENS`](../3_LLMs_and_TOKENS/) first.

---

## 3. What SOMA AI and SAEF are

| Piece | What it is |
|-------|------------|
| **SOMA AI** | A project focused on **AI footprint** methodology and tools (carbon, and related factors). |
| **SAEF** | Their **versioned** emission-factor dataset — CSV-style tables + docs + optional `saef` Python package. |
| **Your job** | Pick **class** + **region** (assumptions), plug in **tokens**, label result as **estimate**. |

**Layman:** every prompt → answer trip uses **electricity in a data centre**. SOMA does **not** hook a meter to your HTTP request. It **estimates** footprint from **token counts**, **model size band**, **serving region**, and published **energy / carbon factors**.

**What goes into a typical LLM inference estimate (conceptually):**

| Input you provide or assume | What SAEF uses it for |
|------------------------------|------------------------|
| Input (prompt) tokens | Less energy per token than output (in the full formula) |
| Output (completion) tokens | Usually the heavier part of inference |
| Model class (small / mid / frontier) | Wh per token, hardware, training share |
| Cloud / grid region | kg CO₂e per kWh (electricity term) |
| Optional: cached prompt tokens | Lower weight than uncached input (agentic workloads) |

**Estimates vs measurements**

| | SOMA / SAEF | Your laptop power meter |
|---|-------------|-------------------------|
| **Measures** | Nothing on your wire | Actual watts (if you instrument hardware) |
| **Estimates** | kg CO₂e from factors + tokens + assumptions | — |
| **Good for** | Comparing designs, reporting bands, learning | One machine, one run |

Dataset citation (when you use their numbers in a report or repo):

- DOI: [10.5281/zenodo.20443585](https://doi.org/10.5281/zenodo.20443585)

---

## 4. Why tokens are the starting point

Cloud LLM responses often include **usage**:

```text
prompt_tokens      → your question (input)
completion_tokens  → model answer (output)
total_tokens       → sum (what many dashboards show)
```

You already use this pattern for **cost**:

```text
cost ≈ (prompt_tokens / 1_000_000) × input_price
     + (completion_tokens / 1_000_000) × output_price
```

**CO₂e is parallel:** tokens × **energy / hardware / training shares** × **grid**, rolled into factors SAEF publishes.

**Layman:** tokens are a **receipt** for how much work the model did; SAEF turns that receipt into **estimated pollution**, given where and how big the model class is assumed to be.

---

## 5. The idea behind the formula

SAEF splits the story into parts:

```text
1) Electricity at inference
   tokens → effective work → kWh at server + data center (PUE) → × grid intensity

2) Plus modelled fixed shares (same order of idea for all calls of that class)
   embodied hardware + data-centre construction + amortised training
```

So it is **not** only:

```text
tokens × grid intensity   ← too simple; misses PUE, server load, hardware, training
```

**Input vs output:** generating an answer usually costs **more energy per token** than reading the prompt. SAEF uses **weights** (e.g. input tokens count less than output tokens) in the **full** formula.

---

## 6. The easy one-line version

When you accept SAEF’s **default mix** of input/output and use their **combined** factor **F** (kg CO₂e per **million billed tokens**):

```text
kg CO₂e ≈ (billed_tokens / 1_000_000) × F
```

| Symbol | Meaning |
|--------|---------|
| `billed_tokens` | Usually `total_tokens` from the API |
| `F` | From SAEF table: **model class** + **region** |

Example factors from SOMA’s mid-size class **B** (illustrative — check current SAEF for your version):

| Region (example) | F (kg CO₂e per 1M tokens, total) |
|------------------|----------------------------------|
| EU North — Sweden | ~0.00688 |
| US East — N. Virginia | ~0.0246 |

Same token count, **~3.6×** higher in the US example — mostly **grid electricity**, not because the model is different.

**Full form** (when you have prompt/output split and want cache-aware math):

```text
T_eff = (T_out + W_in × T_in + W_cache × T_cache) / D

kg CO₂e = (T_eff / 1e6) × (E × g + e_hw + e_dc) + (T_billed / 1e6) × e_train
```

You do not need to memorize this on day one. Use the **one-line** form for learning; use the **full** form when your app tracks cached tokens or odd input/output ratios.

Details: [SOMA formula page](https://somaai.earth/ai-footprint/how-to/llm-token-co2e-formula).

---

## 7. A tiny worked example

Suppose one API call reports:

```text
total_tokens = 500_000   (half a million)
```

Assume class **B**, region **US East**, and `F = 0.0246` kg CO₂e per 1M tokens:

```text
kg CO₂e = (500_000 / 1_000_000) × 0.0246
        = 0.5 × 0.0246
        = 0.0123 kg CO₂e
```

That is about **12 grams** CO₂e — an **estimate**, not a measurement.

For **10 million** tokens in the same class/region, SOMA’s table gives **~0.246 kg** total (electricity + hardware + construction + training share in their model).

---

## 8. What changes the number a lot

| Knob | Why it matters |
|------|----------------|
| **Model class** | Bigger models → more Wh per token. |
| **Region / grid** | Clean grid (e.g. Sweden) vs coal-heavy mix (e.g. some US grids). |
| **Input vs output mix** | Long answers → more completion tokens → higher footprint. |
| **Your assumption** | APIs rarely tell you **which data center** served you; you must **pick a scenario** and label it. |

For **OpenAI vs Granite** comparisons (see [`LLM_Model_Evaluation_Carbon_Footprint/`](./LLM_Model_Evaluation_Carbon_Footprint/)):

- Fair **relative** comparison: same questions, same assumed class/region for both — “who used more tokens?” often dominates.
- **Absolute** kg CO₂e: only as good as your **class + region** guesses for each provider.

---

## 9. Common mistakes

| Mistake | Why it is wrong |
|---------|------------------|
| `tokens × grid intensity` only | Skips PUE, server/idle uplift, hardware, training terms. |
| Treating estimate as exact | No smart meter on your HTTP request. |
| Wrong model class | `gpt-4.1-nano` vs `granite-tiny` need a **SAEF class mapping**, not just the name string. |
| Double-counting “reasoning” tokens | If they are already in billed output, do not multiply again. |
| Using text-token factors for images/audio | SAEF has **other rows** per modality. |

---

## 10. How this connects to your LLM comparison project

Your [`LLM_Model_Evaluation_carbon_footprint.py`](./LLM_Model_Evaluation_Carbon_Footprint/LLM_Model_Evaluation_carbon_footprint.py) script already prints:

```text
answers → latency → tokens / cost
```

A natural **next step** (optional):

```text
answers → latency → tokens / cost / estimated CO₂e (SAEF)
```

You already store `prompt_tokens` and `completion_tokens` in `main()` — enough for the full SAEF form later.

Design choices to document in the README when you add it:

1. SAEF **model class** for OpenAI and for Granite.
2. **Region** assumption (or two columns: EU vs US).
3. Factor version (e.g. dataset v3.8.0) and link to SOMA how-to.

---

## 11. RAG pipelines — what SOMA covers (and what it does not)

This section folds in ideas from the [ChatGPT notes](https://chatgpt.com/s/t_6b1cdf6e2468819181b01b36a7d7d339) and ties to your **topic 22** RAG labs ([`22_ADVANCED_RAG_HYBRID_SEARCH_RE-RANK_FAISS`](../22_ADVANCED_RAG_HYBRID_SEARCH_RE-RANK_FAISS/)).

A typical **FAISS + cross-encoder** RAG path looks like:

```text
User query
    → embedding model (API or local)
    → FAISS retrieval (e.g. top 4)
    → cross-encoder re-rank (e.g. top 2)
    → LLM final answer (most tokens billed here)
```

**Where SAEF helps first:** the **LLM step** — token-based CO₂e using the formulas in this chapter.

**Where SAEF does not automatically help:** local **CPU/GPU** work for FAISS, hybrid keyword search, or cross-encoder scoring. Those use electricity on **your** machine or a GPU you pay for, but they are **not** the same as “million LLM tokens × F” unless you add a **separate** model (runtime measurement, or SAEF rows for embeddings / other modalities).

| Stage | Footprint — rough approach |
|-------|----------------------------|
| **Embedding API** | SAEF modality / embedding factors (not the text-chat token row) |
| **FAISS / keyword search** | Mostly CPU energy — measure time + hardware, or omit in v1 |
| **Cross-encoder re-rank** | CPU/GPU inference — measure or approximate separately |
| **LLM answer** | **Start here:** `prompt_tokens` + `completion_tokens` → SAEF |

**Layman:** SOMA is strong for **“how dirty was the big cloud model call?”** Your RAG stack also spends energy **before** that call — do not forget that when you tell a “green RAG” story.

---

## 12. Energy-aware RAG — experiment idea

**Question:** does a **smarter** RAG pipeline use **less** carbon, or only **better** answers?

Compare three designs on the **same questions** (from topic 22):

| Approach | Idea |
|----------|------|
| **A — Naive RAG** | Retrieve a lot, stuff context, big LLM prompt |
| **B — FAISS + cross-encoder** | Tighter shortlist, hopefully smaller / better context |
| **C — Optimized tokens** | Same as B but cap context chunks, shorter system prompt, smaller model class |

**Measure on each run:**

1. Total **input** tokens (and **output** tokens) on the **LLM** call  
2. **Latency** (you already time this in labs)  
3. **Estimated CO₂e** on the LLM call (SAEF, stated class + region)  
4. (Optional) wall-clock or power for embed / FAISS / re-rank  

Then plot **quality** (your judgment, or a metric from topic 12) vs **tokens** vs **estimated CO₂e**.

**Do not assume re-ranking is automatically greener.** Re-ranking adds **compute** up front. It can still win overall if it **cuts LLM input tokens** or avoids a **larger** model — but that is an **experiment**, not a rule.

Talk title sketch (conference / blog): *Energy-aware RAG — trade-offs between retrieval accuracy, latency, and carbon footprint.*

---

## 13. What to read next

| Step | Action |
|------|--------|
| 1 | Read SOMA’s [LLM token CO₂e formula](https://somaai.earth/ai-footprint/how-to/llm-token-co2e-formula) once with your token table from a real run. |
| 2 | Skim [methodology](https://somaai.earth/ai-footprint/methodology) when you move past the one-line `F` form. |
| 3 | Download or cite SAEF via [Zenodo](https://doi.org/10.5281/zenodo.20443585). |
| 4 | Optional: [SOMA app](https://app.somaai.earth/) or `pip install saef` (check license if you redistribute data). |
| 5 | Add a CO₂e column to [`LLM_Model_Evaluation_carbon_footprint.py`](./LLM_Model_Evaluation_Carbon_Footprint/LLM_Model_Evaluation_carbon_footprint.py) (constants-first is fine). |
| 6 | Optional: add LLM-only SAEF totals to a topic-22 RAG script and run experiment A vs B vs C above. |

**One sentence to remember:**

> **Same tokens, stated class and region → SAEF gives an estimated kg CO₂e; treat it like approximate cost — useful for comparison, not a bill from the atmosphere.**