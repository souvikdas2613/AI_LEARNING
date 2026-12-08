# `rag.py` — every step explained (FAISS + cross-encoder)

Walkthrough of [`rag.py`](./rag.py) in this folder (`FAISS_RE_RANK_PROJECT`).

**Same shape** as [`../FAISS_PROJECT/rag.py`](../FAISS_PROJECT/rag.py) — **one Python file**.  
**Added in the middle:** FAISS shortlist → **cross-encoder** re-score → compare **FAISS top-1** vs **re-rank top-1** → prompt uses the **re-rank winner**.  
**Not used here:** Chroma, hybrid keyword scores ([`../RE_RANK_PROJECT/`](../RE_RANK_PROJECT/) still has that lab).

Cross-encoder theory: [`../RE_RANK_PROJECT/cross_encoder_explained.md`](../RE_RANK_PROJECT/cross_encoder_explained.md)

```text
knowledge/*.txt  →  embed once  →  FAISS index.add
user question    →  embed  →  FAISS search (shortlist, top SHORTLIST_K by L2)
candidates       →  CrossEncoder(query, doc) on each shortlist doc  →  sort by score
re-rank #1 text  →  chat model  →  answer
(console also shows whether FAISS #1 ≠ re-rank #1)
```

---

## Flowchart

**In short:** every file in the index is embedded once → each question retrieves **`SHORTLIST_K` (4)** by L2 → cross-encoder scores **all 4** → **one** file goes to the chat LLM (re-rank winner).

### One glance (index → shortlist → winner)

```mermaid
flowchart LR
  A["All files<br/>indexed"] --> B["FAISS<br/>keep SHORTLIST_K"]
  B --> C["Cross-encoder<br/>score shortlist"]
  C --> D["Chat LLM<br/>re-rank #1"]
  B -.-> E["Other files<br/>not in shortlist"]
```

### Full path (`rag.py`)

```mermaid
flowchart TB
  subgraph once["Once at startup (import + run)"]
    K["knowledge/*.txt"]
    LD["load_documents()"]
    BUILD["build_faiss_index()<br/>embed each file → IndexFlatL2.add"]
    MAP["row i ↔ filenames[i] ↔ file text"]
    K --> LD --> BUILD --> MAP
  end

  subgraph each["Each question (if __name__ == __main__)"]
    Q["Embed the question"]
    S["FAISS search k = SHORTLIST_K<br/>rank by L2 — lower is closer"]
    POOL["SHORTLIST_K candidates"]
    A["Approach A: FAISS #1"]
    CE["rerank(query, candidates, top_k=len(candidates))"]
    B["Approach B: re-rank #1"]
    CMP["Print RANKING CHANGED or same"]
    P["Prompt = re-rank winner only"]
    LLM["OpenAI chat"]
    OUT["AI : answer"]
    Q --> S --> POOL
    POOL --> A
    POOL --> CE --> B --> CMP --> P --> LLM --> OUT
  end

  MAP --> Q
```

| Step | Paid API | Local |
|------|----------|--------|
| Embed all files (startup) + embed question | OpenAI embeddings | — |
| FAISS `search` (all docs → shortlist) | — | CPU |
| `rerank()` MiniLM (scores each shortlist doc) | — | sentence-transformers |
| Chat completion (one file in prompt) | OpenAI chat | — |

---

## What this script does (one sentence)

Loads `knowledge/*.txt`, builds **FAISS** like the FAISS twin, shortlists the **`SHORTLIST_K` nearest files by L2**, re-scores the **whole shortlist** with a **cross-encoder**, prints **FAISS-only vs re-rank** winners, puts the **re-rank #1** file in the prompt, and asks OpenAI to answer.

---

## FAISS-only vs this file

| Piece | [`FAISS_PROJECT/rag.py`](../FAISS_PROJECT/rag.py) | This `rag.py` |
|-------|--------------------------------------------------|---------------|
| Files | One `rag.py` + `knowledge/` | Same |
| Index | `IndexFlatL2` + `filenames` mapping | Same |
| Retrieve | `search` over all docs (or top-k) | `search` with `SHORTLIST_K=4` |
| Second stage | — | `rerank()` on shortlist |
| Prompt context | Best file by **L2** if you used only FAISS | Best file by **cross-encoder** (`reranked_all[0]`) |
| Teaching extra | — | Prints Approach A vs B + `RANKING CHANGED` |
| Extra import | — | `sentence_transformers.CrossEncoder` |

**In short:** FAISS finds a **pool** fast; the cross-encoder **chooses** what the answer LLM sees.

---

## Why this pipeline (cost and quality)

| Step | Cost type | Idea |
|------|-----------|------|
| Embeddings | API (OpenAI) | Once per file at startup + once per question |
| FAISS `search` | Local CPU | Cheap vs stuffing every doc into the prompt |
| Cross-encoder | Local CPU/GPU | Sorting without another **chat** LLM call |
| Chat | API | **One** re-rank winner in the prompt |

### FAQ: why not re-rank every file (no FAISS)?

With **nine** whole-file vectors, scoring every doc with a cross-encoder each question is still workable in a lab. In production (millions of chunks), you **shortlist first** (FAISS / hybrid), then re-rank **only that pool**. FAISS is cheap recall; the cross-encoder is precise judging on a small set.

---

## Constants (must match `rag.py`)

| Name | Value | Meaning |
|------|--------|---------|
| `SHORTLIST_K` | **4** | FAISS returns up to 4 nearest files (L2) |
| `top_k` in `rerank(...)` | **`len(candidates)`** | Score and print the **full** shortlist; no separate `RERANK_K` constant |
| Prompt | **1 file** | `rerank_winner = reranked_all[0]` — single `RAG_Context` |
| Knowledge files | **9** (current) | All `knowledge/*.txt` — e.g. `python.txt`, `machine_learning.txt`, `ai_neural_networks.txt`, … |

---

## Demo query (FAISS vs re-rank)

Question that **splits** the two approaches with the current corpus:

```text
How are systems that learn from data related to technologies that use multiple layers to identify complex patterns?
```

Typical outcome:

| Approach | Picks | Why (teaching) |
|----------|--------|----------------|
| **A — FAISS only** | `machine_learning.txt` | Strong match on *learning from data* / classical ML |
| **B — re-rank** | `ai_neural_networks.txt` | Actually explains ML ↔ Deep Learning / layers |

Restart `python rag.py` after editing `knowledge/` — embeddings are built at startup.

---

## Line map (`rag.py`)

Matches the current file (~150 lines).

| Lines | What |
|-------|------|
| 1–7 | Imports (`faiss`, `numpy`, `OpenAI`, `CrossEncoder`) |
| 9–11 | `load_dotenv` (chapter + cwd) |
| 13–17 | Models + `SHORTLIST_K = 4` |
| 19–20 | `OpenAI()` client + one `CrossEncoder` |
| 23–30 | `load_documents` |
| 33–38 | `create_embedding` |
| 41–53 | `rerank(query, candidates, top_k)` — pairs → `predict` → sort → slice `top_k` |
| 56–65 | `build_faiss_index` — `filenames` + embed matrix + **FAISS** `add` |
| 68–69 | `load_documents()` → `build_faiss_index(...)` at import time |
| 72–150 | `if __name__ == "__main__":` — banner, loop, FAISS print, Approach A/B, prompt, chat |

**Mapping rule (same as FAISS twin):** FAISS returns a **row index**, not a filename → `filenames[row]`.

**Loop detail:**

- `rerank(user_input, candidates, top_k=len(candidates))` — full shortlist table for the audience.
- `rerank_winner = reranked_all[0]` — only this text goes to the LLM.

---

## Execution order (what runs when)

1. Imports + `.env` + models + `CrossEncoder(...)` (downloads MiniLM on first run)  
2. Define helpers: `load_documents`, `create_embedding`, `rerank`, `build_faiss_index`  
3. `documents = load_documents()`  
4. `index, filenames = build_faiss_index(documents)` — embed every file, `index.add`  
5. When run as main: `input` loop → quit? → embed question → FAISS shortlist → `rerank` → compare → prompt → chat → answer  

---

## Prerequisite packages

```bash
pip install faiss-cpu numpy openai python-dotenv sentence-transformers
```

| Package | Why |
|---------|-----|
| `faiss-cpu` | `import faiss` |
| `sentence-transformers` | `CrossEncoder` |
| `openai` | Embeddings + chat |

---

## How to run

```bash
python rag.py
```

`.env` at `AI_LEARNING/AI_LEARNING/.env`:

```env
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4.1-mini
```

(`MODEL_NAME` works too — same as `FAISS_PROJECT`.)

---

## Example console flow

Demo question (then `quit`). Cross-encoder weight download on first run omitted.

```text
Total documentss you have in Knowledge Base:9

FAISS index ready: 9 vectors, dim=1536

You: How are systems that learn from data related to technologies that use multiple layers to identify complex patterns?

=======================================================
FAISS RETRIEVAL RESULTS
=======================================================
Rank 1: machine_learning.txt | L2 distance: 0.8500
Rank 2: ai_neural_networks.txt | L2 distance: 0.8830
Rank 3: deep_learning.txt | L2 distance: 1.0504
Rank 4: python_automation.txt | L2 distance: 1.4999

APPROACH A: FAISS ONLY
Selected document: machine_learning.txt

APPROACH B: FAISS + CROSS-ENCODER
Rank 1: ai_neural_networks.txt | Relevance score: 7.4230
Rank 2: machine_learning.txt | Relevance score: 6.3582
Rank 3: deep_learning.txt | Relevance score: -6.8914
Rank 4: python_automation.txt | Relevance score: -10.2458

Selected document: ai_neural_networks.txt

-------------------------------------------------------
RESULT: RANKING CHANGED!
FAISS selected: machine_learning.txt
Cross-Encoder selected: ai_neural_networks.txt
-------------------------------------------------------

AI: … (answer from ai_neural_networks.txt context)

You: quit
AI: Goodbye!
```

### What to notice in this run

| Line | Meaning |
|------|---------|
| `9 vectors, dim=1536` | Nine `knowledge/*.txt` files; each embedding has 1536 numbers |
| Ranks **1–4** | `SHORTLIST_K = 4` — other five files never enter this question’s shortlist |
| Approach A vs B | Same shortlist; **different #1** possible after cross-encoder |
| Relevance score | Cross-encoder logit — **higher** = more relevant |
| `RAG_Context` | Whole **re-rank winner** file only — not FAISS #1 when ranking changed |
| `You: quit` | Loop ends |

---

## Limits (on purpose)

| Limit | Why |
|-------|-----|
| One vector per **whole file** | Same teaching choice as FAISS twin |
| Shortlist of 4 from 9 files | Models production “retrieve pool → re-rank”; five files omitted per query |
| L2 not cosine | Matches `FAISS_PROJECT` |
| Re-rank is local, embed + chat are cloud | MiniLM sorts; OpenAI embeds and answers |

---

## Related

| Link | Topic |
|------|--------|
| [`../FAISS_PROJECT/rag.md`](../FAISS_PROJECT/rag.md) | FAISS-only twin, L2 explained |
| [`../RE_RANK_PROJECT/re_rank_project_flow.md`](../RE_RANK_PROJECT/re_rank_project_flow.md) | Hybrid + Chroma re-rank (older path) |
| [`../RE_RANK_PROJECT/cross_encoder_explained.md`](../RE_RANK_PROJECT/cross_encoder_explained.md) | Bi-encoder vs cross-encoder |