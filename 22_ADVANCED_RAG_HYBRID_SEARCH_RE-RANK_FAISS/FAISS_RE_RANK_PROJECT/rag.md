# `rag.py` — every step explained (FAISS + cross-encoder)

Walkthrough of [`rag.py`](./rag.py) in this folder (`FAISS_RE_RANK_PROJECT`).

**Same shape** as [`../FAISS_PROJECT/rag.py`](../FAISS_PROJECT/rag.py) — **one Python file**.  
**Added in the middle:** FAISS shortlist (**2** of 4 files) → **cross-encoder** → prompt uses the **best 1**.  
**Not used here:** Chroma, hybrid keyword scores ([`../RE_RANK_PROJECT/`](../RE_RANK_PROJECT/) still has that lab).

Cross-encoder theory: [`../RE_RANK_PROJECT/cross_encoder_explained.md`](../RE_RANK_PROJECT/cross_encoder_explained.md)

```text
knowledge/*.txt  →  embed once  →  FAISS index.add
user question    →  embed  →  FAISS search (shortlist, 2 of 4 files by L2)
candidates       →  CrossEncoder(query, doc)  →  keep top 1
top 1 text       →  chat model  →  answer
```

---

## Flowchart

**In short:** 4 files in the index → FAISS keeps **2** → cross-encoder keeps **1** → that one file goes to the chat LLM.

### One glance (4 → 2 → 1)

```mermaid
flowchart LR
  A["4 files<br/>indexed"] --> B["FAISS<br/>keep 2"]
  B --> C["Cross-encoder<br/>keep 1"]
  C --> D["Chat LLM<br/>answer"]
  B -.-> E["2 files never retrieved"]
  C -.-> F["1 of the 2 dropped"]
```

### Full path (`rag.py`)

```mermaid
flowchart TB
  subgraph once["Once at startup"]
    K["knowledge/: 4 .txt files"]
    LD["load_documents()"]
    BUILD["build_faiss_index()<br/>embed each file → IndexFlatL2.add"]
    MAP["row i ↔ filenames[i] ↔ file text"]
    K --> LD --> BUILD --> MAP
  end

  subgraph each["Each You : question"]
    Q["Embed the question"]
    S["FAISS search  k = 2<br/>rank by L2 — lower is closer"]
    TWO["2 candidates<br/>text + source + L2"]
    SKIP["Other 2 files<br/>never scored further"]
    CE["rerank()<br/>pairs: query + each of the 2 docs"]
    WIN["Keep 1 winner<br/>highest rerank_score"]
    P["Prompt = that 1 file only"]
    LLM["OpenAI chat"]
    OUT["AI : answer"]
    Q --> S --> TWO
    S -.-> SKIP
    TWO --> CE --> WIN --> P --> LLM --> OUT
  end

  MAP --> Q
```

| Step | Paid API | Local |
|------|----------|--------|
| Embed 4 files (startup) + embed question | OpenAI embeddings | — |
| FAISS `search` (4 → 2) | — | CPU |
| `rerank()` MiniLM (2 → 1) | — | sentence-transformers |
| Chat completion (1 file in prompt) | OpenAI chat | — |

---

## What this script does (one sentence)

Loads `knowledge/*.txt`, builds a **FAISS** index like the FAISS twin, shortlists the **2** nearest files by **L2**, re-scores them with a **cross-encoder**, puts only the **best 1** in the prompt, and asks OpenAI to answer.

---

## FAISS-only vs this file

| Piece | [`FAISS_PROJECT/rag.py`](../FAISS_PROJECT/rag.py) | This `rag.py` |
|-------|--------------------------------------------------|---------------|
| Files | One `rag.py` + `knowledge/` | Same |
| Index | `IndexFlatL2` + `filenames` mapping | Same |
| Retrieve | `search` over all docs | `search` with `SHORTLIST_K=2` (2 of 4 files) |
| Second stage | — | `rerank()` → `RERANK_K=1` |
| Prompt context | **One** best file by L2 | **One** best file after cross-encoder |
| Extra import | — | `sentence_transformers.CrossEncoder` |

**In short:** FAISS finds a **pool** fast; the cross-encoder **chooses** what the answer LLM sees.

---

## Why this pipeline (cost and quality)

| Step | Cost type | Idea |
|------|-----------|------|
| Embeddings | API (OpenAI) | Once per file at startup + once per question |
| FAISS `search` | Local CPU | Cheap vs stuffing every doc into the prompt |
| Cross-encoder | Local CPU/GPU | Sorting without another **chat** LLM call |
| Chat | API | One winner only — 2 candidates scored locally, 2 files never enter the prompt |

---

## Constants (must match `rag.py`)

| Name | Value | Meaning |
|------|--------|---------|
| `SHORTLIST_K` | **2** | FAISS returns 2 of 4 files (L2) |
| `RERANK_K` | **1** | Cross-encoder keeps the single best for the prompt |
| Knowledge files | **4** | `python.txt`, `mysql.txt`, `weather.txt`, `machine_learning.txt` |

---

## Line map (`rag.py`)

Matches the current file (130 lines).

| Lines | What |
|-------|------|
| 1–7 | Imports (`faiss`, `numpy`, `OpenAI`, `CrossEncoder`) |
| 9–11 | `load_dotenv` (chapter + cwd) |
| 13–19 | Models + `SHORTLIST_K = 2` + `RERANK_K = 1` |
| 21–22 | `OpenAI()` client + one `CrossEncoder` |
| 25–32 | `load_documents` |
| 35–40 | `create_embedding` |
| 43–55 | `rerank` — pairs → `predict` → sort → slice `top_k` |
| 58–67 | `build_faiss_index` — `filenames` + embed matrix + **FAISS** `add` |
| 70–72 | `load_documents()` → `build_faiss_index(...)` → print size |
| 74–76 | Banner |
| 78–82 | Loop start + `quit` / `exit` |
| 84–99 | Embed question → `search(k=min(2, ntotal))` → print L2 shortlist → `candidates` |
| 101–106 | Re-rank → print the **1** winner |
| 108–115 | Join winner text(s) → `prompt` |
| 117–129 | Chat completion + print answer |

**Mapping rule (same as FAISS twin):** FAISS returns a **row index**, not a filename → `filenames[row]`.

---

## Execution order (what runs when)

1. Imports + `.env` + models + `CrossEncoder(...)` (downloads MiniLM on first run)  
2. Define `load_documents`, `create_embedding`, `rerank`, `build_faiss_index`  
3. `documents = load_documents()`  
4. `index, filenames = build_faiss_index(documents)` — embed every file, `index.add`  
5. Forever: `input` → quit? → embed question → FAISS shortlist → `rerank` → prompt → chat → answer  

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

Real run of [`rag.py`](./rag.py) (`python rag.py`, then `what is python ?`, then `quit`). Cross-encoder weight download on first run is omitted below.

```text
FAISS index ready: 4 vectors, dim=1536


========================================
  My AI Assistant (FAISS + re-rank)
========================================


You : what is python ?

1) FAISS shortlist (L2 — lower is closer):
Rank 1: python.txt  (L2 distance: 0.7979)
Rank 2: machine_learning.txt  (L2 distance: 1.6539)

2) Cross-encoder re-rank → keep top 1...

3) Winners after re-rank (go into the prompt):
- python.txt  rerank=10.153


AI_ASSISTANT_PROMPT: Use ONLY the Context below to answer.
If the user typed a topic or keyword (not a full question), briefly explain what it is using the Context.
If the Context truly has nothing relevant, say 'I don't know.'

RAG_Context: Python is a high-level programming language.

It is widely used for Artificial Intelligence,
Machine Learning,
Data Science,
Automation,
and Web Development.


USER_INPUT: what is python ?

AI : Python is a high-level programming language that is widely used for Artificial Intelligence, Machine Learning, Data Science, Automation, and Web Development.

You : quit

AI  : Goodbye! Have a great day.
```

### What to notice in this run

| Line | Meaning |
|------|---------|
| `4 vectors, dim=1536` | Four `knowledge/*.txt` files; each embedding has 1536 numbers |
| Ranks **1–2** only | `SHORTLIST_K = 2` — `mysql.txt` and `weather.txt` never appear |
| `rerank=10.153` | Cross-encoder logit on `(query, python.txt)` — **higher** = more relevant |
| `RAG_Context` | Whole **winner** file only (`RERANK_K = 1`) — not the FAISS #2 file |
| `AI : …` | Chat model answers from that one file |
| `You : quit` | Loop ends |

---

## Limits (on purpose)

| Limit | Why |
|-------|-----|
| One vector per **whole file** | Same teaching choice as FAISS twin |
| Only 4 sample files | FAISS keeps **2**; re-rank keeps **1** — two files never reach the LLM |
| L2 not cosine | Matches `FAISS_PROJECT` |
| Re-rank is local, embed + chat are cloud | MiniLM sorts; OpenAI only embeds and answers |

---

## Related

| Link | Topic |
|------|--------|
| [`../FAISS_PROJECT/rag.md`](../FAISS_PROJECT/rag.md) | FAISS-only twin, L2 explained |
| [`../RE_RANK_PROJECT/re_rank_project_flow.md`](../RE_RANK_PROJECT/re_rank_project_flow.md) | Hybrid + Chroma re-rank (older path) |
| [`../RE_RANK_PROJECT/cross_encoder_explained.md`](../RE_RANK_PROJECT/cross_encoder_explained.md) | Bi-encoder vs cross-encoder |