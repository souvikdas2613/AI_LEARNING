# `rag.py` — every step explained

**Chapter 25 working copy** — same RAG as topic 12 [`MULTI_DOCS_FULL_REAL_RAG_EXAMPLE`](../../12_RAG_Retrieval_Augmented_Generation/MULTI_DOCS_FULL_REAL_RAG_EXAMPLE/), plus **Langfuse** tracing (**25.4**). Retrieval logic is unchanged; each user question sends one nested trace to your self-hosted UI ([`../3_langfuse_setup_with_podman.md`](../3_langfuse_setup_with_podman.md)).

Walkthrough of [`rag.py`](./rag.py), in the **same order** as the file (top → bottom). Every important line is covered.

When you ask for a **deeper explanation** in chat, the answer is also added under **[§20 Deeper dives](#20-deeper-dives--questions-and-answers)** so this file stays the single place to revisit.

## 1. Langfuse env and client (read this first)

These are **app** settings for `rag.py`. They are **not** the secrets in `~/langfuse/.env` (Podman server — Postgres, `NEXTAUTH_*`, etc.). Get Langfuse keys from the UI: **http://localhost:3000** → your project → **Settings → API Keys** (`pk-lf-...`, `sk-lf-...`).

### 1.1 Values to set in `.env`

Put this in the `.env` file that your run loads (see below). Same file as `OPENAI_API_KEY` / `MODEL_NAME` is fine.

| Variable | Example | Purpose |
|----------|---------|---------|
| `OPENAI_API_KEY` | `sk-...` | OpenAI embeddings + chat |
| `MODEL_NAME` | `gpt-4o-mini` | Chat model (`CHAT_MODEL` in code) |
| `LANGFUSE_PUBLIC_KEY` | `pk-lf-...` | Langfuse project **public** key |
| `LANGFUSE_SECRET_KEY` | `sk-lf-...` | Langfuse project **secret** key |
| `LANGFUSE_BASE_URL` | `http://localhost:3000` | Self-hosted Langfuse API / UI host |
| `LANGFUSE_HOST` | (optional) | Same as `LANGFUSE_BASE_URL`; SDK accepts either |

```env
OPENAI_API_KEY=...
MODEL_NAME=gpt-4o-mini
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_BASE_URL=http://localhost:3000
```

### 1.2 How `rag.py` reads them

```text
.env file
    │
    ▼
load_dotenv(override=True)          # line 8 — loads KEY=value into os.environ
    │
    ├─► OPENAI_API_KEY, MODEL_NAME    # os.getenv("MODEL_NAME") → CHAT_MODEL
    │   client = OpenAI()            # line 15 — uses OPENAI_API_KEY from env
    │
    └─► LANGFUSE_PUBLIC_KEY
        LANGFUSE_SECRET_KEY
        LANGFUSE_BASE_URL / HOST
            │
            ▼
        langfuse = get_client()       # line 16 — SDK reads env; connects to :3000
```

- **`get_client()`** — no arguments in our script; credentials and host come from **environment variables** after `load_dotenv`.
- **`@observe(...)`** — decorators register spans/generations; data is sent through that client.
- **`langfuse.update_current_span(...)`** — extra fields on the **current** `@observe` function (e.g. `embed_user_question` metadata, `retrieve_best_document` scores).
- **`langfuse.update_current_generation(...)`** — same for **`generate_answer`** (`as_type="generation"`): model, prompt, answer, token counts.
- **`langfuse.flush()`** on **`quit`** — send buffered events before exit.

`load_dotenv(override=True)` looks for a file named **`.env` in the process working directory** when you start Python. If your editor injects env vars another way, those work too as long as they are in `os.environ` before `get_client()` runs.

---

This is a **mini real RAG** loop (no vector DB yet):

```text
knowledge/*.txt  →  load-documents + embedding-for-documents (startup; Langfuse spans)
user question    →  naive-rag-query (root trace in UI)
                   ├─ query-embedding → embedding-for-documents
                   ├─ document-retrieval → cosine_similarity × each file
                   └─ generate-answer (chat model + tokens)
terminal         →  topic-12 scores/prompt/answer + lines Observability: <step>
Langfuse UI      →  http://localhost:3000 (Tracing)
```

**Related (topic 12):**

- [`cosine_similarity.md`](../../12_RAG_Retrieval_Augmented_Generation/cosine_similarity.md)
- [`embedding_demo.md`](../../12_RAG_Retrieval_Augmented_Generation/embedding_demo.md)
- [`cosine_similarity_test.md`](../../12_RAG_Retrieval_Augmented_Generation/COSINE_SIMILARITY_TEST_EXMAPLE_1/cosine_similarity_test.md)
- [`2_rag_architecture_and_workflow.md`](../../12_RAG_Retrieval_Augmented_Generation/2_rag_architecture_and_workflow.md)
- [`6_vector_store.md`](../../12_RAG_Retrieval_Augmented_Generation/6_vector_store.md)

---

## 2. What this script does (one sentence)

Loads text files from `knowledge/`, embeds them with `text-embedding-3-small`, and for each user message finds the closest file by cosine similarity, then asks a **chat** model to answer using only that file as context.

---

## 3. Index

| # | Topic |
|---|--------|
| 1 | [Langfuse env and client (read this first)](#1-langfuse-env-and-client-read-this-first) |
| 2 | [What this script does](#2-what-this-script-does-one-sentence) |
| 4 | [Line map (`rag.py`)](#4-line-map-ragpy) |
| 5 | [Execution order](#5-execution-order-what-runs-when) |
| 6–13 | [Code — Steps 1–8](#6-step-1--imports) |
| 14 | [Langfuse observability (25.4)](#14-langfuse-observability-254) |
| 14.2 | [What `@observe` is for](#142-what-observe-is-for) |
| 14.4 | [Langfuse UI screenshots](#144-langfuse-ui-screenshots) |
| 15 | [Full RAG map](#15-full-rag-map-for-this-file) |
| 16 | [Limits of this toy RAG](#16-limits-of-this-toy-rag-on-purpose) |
| 17 | [How to run](#17-how-to-run) |
| 18 | [Example output](#18-example-output-with-debug-prints) |
| 19 | [Explain the output](#19-explain-the-output) |
| 20 | [Deeper dives — your questions](#20-deeper-dives--questions-and-answers) |
| 20.2 | [`update_current_generation` (lines 98–107)](#202-what-does-langfuseupdate_current_generation-do-lines-98107) |

---

## 4. Line map (`rag.py`)

| Lines | What |
|-------|------|
| 1–6 | Imports (`openai`, `dotenv`, **`langfuse`**, `numpy`, `Path`) |
| 8–16 | `load_dotenv`, models, `OpenAI()`, **`langfuse = get_client()`** |
| 18–23 | `@observe("cosine_similarity")` + **`print("Observability: cosine_similarity")`** |
| 26–35 | `@observe("load-documents")` **`load_documents`** |
| 37–44 | `@observe("embedding-for-documents")` **`create_embedding`** |
| 47–54 | `@observe("query-embedding")` **`embed_user_question`** + `update_current_span` metadata |
| 57–80 | `@observe("document-retrieval")` **`retrieve_best_document`** + `update_current_span` output |
| 83–108 | `@observe("generate-answer", as_type="generation")` **`generate_answer`** + `update_current_generation` |
| 111–128 | `@observe("naive-rag-query")` **`answer_one_question`** — build prompt, call generate |
| 131–136 | Startup: `load_documents()` + embed each file → `document_embeddings` (Langfuse spans) |
| 138–140 | Banner prints |
| 142–150 | `while True` → `quit` + **`langfuse.flush()`** → else **`answer_one_question`** → print answer |

---

## 5. Execution order (what runs when)

1. Imports  
2. `load_dotenv`, models, `OpenAI()`, **`langfuse = get_client()`**  
3. Define observed helpers (`cosine_similarity`, `load_documents`, `create_embedding`, …) — not all called yet  
4. **`documents = load_documents()`** — prints `Observability: load-documents`; Langfuse span  
5. For each file: **`create_embedding(content)`** — prints `Observability: embedding-for-documents` per file; fills `document_embeddings`  
6. Print banner  
7. Forever loop: `input` → `quit`? → **`langfuse.flush()`** and exit → else **`answer_one_question`** (prints `Observability: naive-rag-query` then nested steps) → print `AI :` answer  

---

## 6. Step 1 — Imports

```python
from openai import OpenAI
from dotenv import load_dotenv
from langfuse import get_client, observe
import os
import numpy as np
from pathlib import Path
```

| Line | Role |
|------|------|
| `from openai import OpenAI` | Official OpenAI Python SDK — embeddings **and** chat |
| `from dotenv import load_dotenv` | Load key/model names from a `.env` file |
| `from langfuse import get_client, observe` | Langfuse Python SDK — client + `@observe` decorator |
| `import os` | `os.getenv(...)` to read environment variables |
| `import numpy as np` | Arrays + `dot` + `norm` for cosine |
| `from pathlib import Path` | Clean path / `glob` / `read_text` for `knowledge/` |

No Gradio. No vector DB library. OpenAI + NumPy + files + **Langfuse tracing**.

---

## 7. Step 2 — Env and two different models

```python
load_dotenv(override=True)
openai_api_key = os.getenv("OPENAI_API_KEY")

# Embedding model ≠ chat model

EMBEDDING_MODEL = "text-embedding-3-small"
CHAT_MODEL = os.getenv("MODEL_NAME")
client = OpenAI()
langfuse = get_client()
```

| Line | Meaning |
|------|---------|
| `load_dotenv(override=True)` | Read `.env` into `os.environ`. `override=True` means `.env` values replace any already-set env vars of the same name |
| `openai_api_key = os.getenv("OPENAI_API_KEY")` | Pull the key into a Python variable. **Not** passed into `OpenAI()` below — the client still reads the key from the environment itself. (Variable is unused later; harmless / leftover for debugging.) |
| Comment `# Embedding model ≠ chat model` | Reminder: do not reuse one string for both jobs |
| `EMBEDDING_MODEL = "text-embedding-3-small"` | Hard-coded embedding model for **all** `embeddings.create` calls |
| `CHAT_MODEL = os.getenv("MODEL_NAME")` | Chat model from `.env` (e.g. `gpt-4.1-nano`). Used **only** in `chat.completions.create` |
| `client = OpenAI()` | One client object; uses env `OPENAI_API_KEY` for auth |
| `langfuse = get_client()` | Langfuse client; reads `LANGFUSE_*` from environment after `load_dotenv` |

**Never** put `text-embedding-3-small` into `chat.completions.create` — OpenAI will reject / refuse sampling (403 / not allowed to sample).

If `MODEL_NAME` is missing from `.env`, `CHAT_MODEL` is `None` and the chat call will fail — keep `MODEL_NAME` set.

---

## 8. Step 3 — `cosine_similarity` (line by line)

```python
@observe(name="cosine_similarity")
def cosine_similarity(vector1, vector2):
    print ("Observability: cosine_similarity")
    v1 = np.array(vector1)
    v2 = np.array(vector2)
    return np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
```

| Line | Why |
|------|-----|
| `@observe(name="cosine_similarity")` | Langfuse span on **every** similarity call (4× per question inside retrieval) |
| `print ("Observability: cosine_similarity")` | CLI hint that this step ran (optional debug; not required by Langfuse) |
| `def cosine_similarity(vector1, vector2):` | Helper: two embeddings in → one float out |
| `v1 = np.array(vector1)` | OpenAI returns a Python `list` of floats; NumPy needs an array for `dot` / `norm` |
| `v2 = np.array(vector2)` | Same for the second vector |
| `np.dot(v1, v2)` | Dot product \(A \cdot B\) |
| `np.linalg.norm(v1)` / `norm(v2)` | Lengths \(\|A\|\), \(\|B\|\) |
| Divide | Full cosine \(\dfrac{A\cdot B}{\|A\|\|B\|}\) — compares **direction** |

OpenAI embeddings are normalized by default, so for those vectors cosine ≈ dot product alone. Full formula is always safe. Theory: [`../../12_RAG_Retrieval_Augmented_Generation/cosine_similarity.md`](../../12_RAG_Retrieval_Augmented_Generation/cosine_similarity.md).

Defined here; **called later** when scoring the question against each document.

---

## 9. Step 4 — `load_documents` (line by line)

```python
@observe(name="load-documents")
def load_documents():
    print ("Observability: load-documents")
    documents = {}
    folder = Path("knowledge")
    for file in folder.glob("*.txt"):
        documents[file.name] = file.read_text(
            encoding="utf-8"
        )
    return documents
```

| Line | Why |
|------|-----|
| `documents = {}` | Empty dict; will map filename → file text |
| `folder = Path("knowledge")` | Relative folder next to **current working directory** when you run the script |
| `folder.glob("*.txt")` | Only `.txt` files (skips other types) |
| `file.name` | Basename only, e.g. `python.txt` (not full path) — used as dict key and in “Best document” prints |
| `file.read_text(encoding="utf-8")` | Read whole file as one Unicode string |
| `documents[file.name] = ...` | Store text under that filename |
| `return documents` | Hand the filled dict to the caller |

If `knowledge/` is missing or empty, you get `{}` or a crash on missing folder — run from the correct directory with `.txt` files present.

---

## 10. Step 5 — `create_embedding` (line by line)

```python
@observe(name="embedding-for-documents")
def create_embedding(content):
    print ("Observability: embedding-for-documents")
    embedding1 = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=content,
    ).data[0].embedding
    return embedding1
```

| Piece | Why |
|-------|-----|
| `def create_embedding(content):` | One helper for “string → vector” (docs and questions) |
| `client.embeddings.create(...)` | HTTPS call to OpenAI embeddings API |
| `model=EMBEDDING_MODEL` | Must be `text-embedding-3-small` (or another **embedding** model) |
| `input=content` | The text to embed (full file, or user message) |
| `.data` | List of embedding results (one per input string) |
| `[0]` | First (only) input in this call |
| `.embedding` | The vector: Python `list` of floats (default **1536** dims) |
| `return embedding1` | Caller stores or compares this list |

Same pattern as [`../../12_RAG_Retrieval_Augmented_Generation/embedding_demo.md`](../../12_RAG_Retrieval_Augmented_Generation/embedding_demo.md). Used at startup (each file) and each turn (user question).

---

## 11. Step 6 — Index at startup (line by line)

```python
documents = load_documents()

document_embeddings = {}

for filename, content in documents.items():
    document_embeddings[filename] = create_embedding(content)
```

| Line | Why |
|------|-----|
| `documents = load_documents()` | Actually run the loader — now you have text in RAM |
| `document_embeddings = {}` | Second dict: filename → **vector** (not text) |
| `for filename, content in documents.items():` | Unpack each key/value from `documents` |
| `document_embeddings[filename] = create_embedding(content)` | One API embed call per file; store the vector under the same filename |

```text
documents["python.txt"]           = "Python is a high-level..."
document_embeddings["python.txt"] = [0.01, -0.02, ..., ]  (1536 floats)
```

This is the **ingest / index** phase (in memory — not Chroma/FAISS). After this, the chat loop only embeds the **question**, not every file again (saves time/cost).

**Langfuse:** this block also creates root-level traces/spans such as **`load-documents`** and one **`embedding-for-documents`** per file (visible in **Tracing** if you do not filter to `naive-rag-query` only).

---

## 12. Step 7 — Banner

```python
print("=" * 40)
print("      My AI Assistant")
print("=" * 40)
```

| Line | Why |
|------|-----|
| `"=" * 40` | String of 40 equals signs — decorative border |
| Middle print | Title line |
| No API | Pure UI before the interactive loop |

---

## 13. Step 8 — Chat loop: retrieve then generate

```python
while True:
    user_input = input("\nYou : ")
```

| Line | Why |
|------|-----|
| `while True:` | Infinite loop until `break` on `quit` |
| `input("\nYou : ")` | Wait for keyboard; `"\nYou : "` is the prompt shown in the terminal |
| `user_input` | Exact string the user typed (this turn) |

### 13.1 Quit

```python
if user_input.lower() == "quit":
    print("\nAI  : Goodbye! Have a great day.")
    langfuse.flush()
    break
```

| Line | Why |
|------|-----|
| `user_input.lower()` | Case-insensitive (`Quit` / `QUIT` also work) |
| `== "quit"` | Exact word after lowercasing — **not** `bye` |
| `print(...)` | Farewell message |
| `langfuse.flush()` | Send any buffered traces to Langfuse before exit |
| `break` | Leave `while True` — script ends |

`bye` is **not** special: it goes through **`answer_one_question`** (embed → retrieve → chat).

### 13.2 One traced turn

```python
answer = answer_one_question(user_input)
print("\nAI :", answer)
```

| Line | Why |
|------|-----|
| `answer_one_question(user_input)` | Parent **`@observe(name="naive-rag-query")`** — prints `Observability: naive-rag-query` first |
| `print("\nAI :", answer)` | Same final answer line as topic 12 |

Inside `answer_one_question`, each helper prints **`Observability: <name>`** then runs the same RAG logic (see [§14 Langfuse observability (25.4)](#14-langfuse-observability-254)).

### 13.3 Embed the question (`embed_user_question`)

```python
question_embedding = embed_user_question(user_input)
```

| Line | Why |
|------|-----|
| `embed_user_question` | Calls `create_embedding` + Langfuse span **`query-embedding`** |
| `question_embedding` | Query vector to compare against every `document_embeddings[...]` |

### 13.4 Score every document, keep the best (`retrieve_best_document`)

```python
best_document = retrieve_best_document(question_embedding, document_embeddings)
# ...
rag_doc_content = documents[best_document]
print(f"\nRAG_DOC_CONTENT: {rag_doc_content}")
```

| Line | Why |
|------|-----|
| `best_score = -1` | Cosine is at least −1; starting at −1 means the **first** file always becomes the initial winner |
| `best_document = None` | Placeholder until the loop sets a filename |
| `for filename, embedding in document_embeddings.items():` | Walk every indexed vector |
| `score = cosine_similarity(question_embedding, embedding)` | Similarity of **this question** vs **this file** |
| `print(f"Score for {filename}: {score}")` | Debug: see all scores |
| `if score > best_score:` | Keep a better match (`>` means a **tie** keeps the earlier file) |
| `best_score = score` | Remember the new high score |
| `best_document = filename` | Remember which file won so far |
| `print(f"Best document: {best_document}")` | Local debug — GPT never sees this filename unless you put it in the prompt (you don’t) |
| `rag_doc_content = documents[best_document]` | Look up the **text** (not the vector) for that filename (inside `answer_one_question`) |
| `langfuse.update_current_span(output=...)` | In `retrieve_best_document` — scores + best file sent to Langfuse |
| `print(f"\nRAG_DOC_CONTENT: ...")` | Show exactly what will be pasted as context |

No minimum threshold: even `0.09` can win if it’s the highest.  
> **Best document ≠ correct document.** Highest cosine among *your* files only.

### 13.5 Augment: build the prompt (and print it)

Built inside `answer_one_question` (same wording as topic 12); uses variable `rag_doc_content`:

```python
prompt = (
    "Use ONLY the Context below to answer.\n"
    "If the user typed a topic or keyword (not a full question), briefly explain what it is using the Context.\n"
    "If the Context truly has nothing relevant, say 'I don't know.'\n\n"
    f"RAG_Context: {rag_doc_content}\n\nUSER_INPUT: {user_input}"
)
print(f"\n\nAI_ASSISTANT_PROMPT: {prompt}")
```

| Piece inside `prompt` | Why |
|-----------------------|-----|
| `Use ONLY the Context below...` | Force grounding — don’t invent from world knowledge |
| Keyword / topic instruction | So `"python"` / `"mysql"` get an explanation, not only full questions |
| `say 'I don't know.'` | When Context can’t answer (france, bye) |
| `\n\n` | Blank lines for readability in the printed prompt |
| `RAG_Context: {rag_doc_content}` | **File text injected here** — this is how knowledge reaches GPT |
| `USER_INPUT: {user_input}` | The user’s typed line |
| `print(...AI_ASSISTANT_PROMPT...)` | Proof of what is sent to the API |

### 13.6 Does GPT know about `python.txt` on my laptop?

**No.** GPT-nano never sees your laptop and never opens `knowledge/python.txt`.

**Wrong mental model**

```text
User: "python"
        ↓
GPT somehow finds python.txt on my PC  ❌  (this does NOT happen)
```

**What actually happens**

```text
1. YOUR Python script
   - already loaded files into `documents` at startup
   - cosine picks best filename, e.g. python.txt
   - RAG_DOC_CONTENT = documents["python.txt"]   ← file TEXT copied into a string

2. YOUR Python builds one big prompt string:
   instructions
   + RAG_Context: <that text>
   + USER_INPUT: python

3. YOUR Python sends that string to OpenAI over HTTPS
   client.chat.completions.create(..., messages=[{"content": prompt}])

4. GPT-nano only reads the characters inside `prompt`
   - It never receives a path like knowledge/python.txt
   - It cannot browse your disk
```

| Who | Role |
|-----|------|
| **Your script** | Librarian — finds the right file, **copies its text** into the message |
| **GPT-nano** | Reader — only reads the message you sent; answers from that text |

Filename `python.txt` is used **locally** only to choose which string becomes `{RAG_DOC_CONTENT}`. The API never gets “look at python.txt on Souvik’s PC.”

### 13.7 Generate with chat model (`generate_answer`)

```python
return generate_answer(prompt)
```

`generate_answer` is **`@observe(name="generate-answer", as_type="generation")`**. It still calls `client.chat.completions.create(...)` the same way; then **`langfuse.update_current_generation`** records model, prompt, answer, and token usage.

| Piece | Why |
|-------|-----|
| `client.chat.completions.create(...)` | Chat Completions API (not embeddings) |
| `model=CHAT_MODEL` | Must be a **chat** model from `.env` (`gpt-4.1-nano`), not the embedding model |
| `update_current_generation` | Langfuse **generation** observation with `usage_details` |
| Return value | Answer string printed in the main loop |

Chat model never searches files itself — it only sees `prompt`.

---

## 14. Langfuse observability (25.4)

### 14.1 Why `pip install langfuse` when Langfuse already runs in Podman?

Full write-up: [§12 in `3_langfuse_setup_with_podman.md`](../3_langfuse_setup_with_podman.md#why-pip-install-langfuse-if-podman-already-runs-langfuse).

**Langfuse Server (Podman)** — containers from 25.3 store and show traces; UI at **http://localhost:3000**.  
**Langfuse Python SDK (`pip install langfuse`)** — runs inside **`rag.py`**; sends traces to the server over HTTP. They are **not** duplicate installs.

| Component | Purpose |
|-----------|---------|
| Podman + Langfuse containers | Host the observability **platform** |
| `pip install langfuse` | **Agent** in your app — `@observe`, `get_client`, `flush` |
| `openai` (pip) | Embeddings and chat calls (unchanged) |

**Analogy:** Podman = monitoring **server** · pip = monitoring **agent** in your RAG app. `podman compose` does **not** instrument Python — only the SDK does.

**Note:** `@observe` also wraps helpers like `load_documents`, `create_embedding`, and `cosine_similarity` in the current file — startup and each cosine call can create **extra** observations in Langfuse (noisy but useful for learning). The **main** trace you filter on in the UI is still **`naive-rag-query`**.

### 14.2 What `@observe` is for

`@observe` comes from the **Langfuse Python SDK** (`from langfuse import observe`). It decorates a function so **each call** becomes an **observation** (span or generation) sent to Langfuse over HTTP — **without** changing your RAG algorithm.

**Purpose:** answer *“What happened for this user question, step by step?”* in **Tracing** at **http://localhost:3000** — not in the terminal.

| What `@observe` gives you | What it does **not** do |
|---------------------------|-------------------------|
| **Timing** — latency per step and overall | **Print** traces to the CLI (unless you add your own `print`, e.g. `Observability: …`) |
| **Input / output** — captured per function (decorator defaults) | Replace **OpenAI** — you still call `embeddings.create` and `chat.completions.create` |
| **Nesting** — child calls show under the parent in the UI | Run inside **Podman** — it runs in **your Python process** and POSTs to the server |
| **`as_type="generation"`** — LLM step with tokens via `update_current_generation` | Change **scores / prompt / answer** logic |

**In this `rag.py`:**

| `@observe` name | On function | Typical role |
|-----------------|-------------|--------------|
| `naive-rag-query` | `answer_one_question` | **Parent** — one user question = one root trace in the UI |
| `query-embedding` | `embed_user_question` | Embed the question |
| `document-retrieval` | `retrieve_best_document` | Cosine scores + best file (`update_current_span`) |
| `generate-answer` (`as_type="generation"`) | `generate_answer` | Chat call + token usage |
| `cosine_similarity` | `cosine_similarity` | Called many times per question (nested under retrieval) |
| `load-documents` | `load_documents` | Runs at startup |
| `embedding-for-documents` | `create_embedding` | Startup index + inside `embed_user_question` |

Nested calls form a **tree**: when `answer_one_question` runs, Langfuse links children created while that parent is active.

**One line:** **`@observe` = “record this function call as part of a Langfuse trace.”** Same idea as wrapping code in a span, with Langfuse names, nesting, and **generation** type for the LLM step.

**CLI vs UI:** Topic-12 debug prints (`Score for …`, `RAG_DOC_CONTENT`, `AI : …`) stay the same. Lines like `Observability: naive-rag-query` are **optional local hints** — the **dashboard** is the real observability view (**Tracing** → open **`naive-rag-query`** → expand children).

### 14.3 Trace tree (matches current `rag.py`)

**Startup (when the script loads, before `You :`):**

```text
load-documents
embedding-for-documents   (once per knowledge/*.txt)
```

**One user question** (filter **Name → naive-rag-query** or open one row in the list):

```text
naive-rag-query              input: e.g. "what is python?"
├── query-embedding
│   └── embedding-for-documents
├── document-retrieval       output: best_document, best_score, scores{}
│   └── cosine_similarity    (× number of .txt files)
└── generate-answer          generation: model, prompt, answer, tokens
```

### 14.4 Langfuse UI screenshots

Screenshots live in [`screenshots/`](./screenshots/). Relative paths below work from this `rag.md` file.

**Tracing list** — filter **isRootObservation: true** and names like `naive-rag-query`, `load-documents`, `embedding-for-documents` (startup + one question):

![Langfuse Tracing list — root observations for naive RAG](./screenshots/langfuse-traces-list.jpg)

**One trace opened** — select **`naive-rag-query`**, **Timeline** / tree: `query-embedding` → `embedding-for-documents`, `document-retrieval` → multiple `cosine_similarity`, then **`generate-answer`** with prompt preview (`what is python?`):

![Langfuse trace detail — naive-rag-query tree and generate-answer](./screenshots/langfuse-trace-detail-tree.jpg)

### 14.5 Functions and SDK pieces

| Function | `@observe` name | Langfuse type | What gets recorded |
|----------|-----------------|---------------|-------------------|
| `answer_one_question` | `naive-rag-query` | span | Whole turn — filter this name in the UI |
| `embed_user_question` | `query-embedding` | span | `embedding_model` in metadata |
| `retrieve_best_document` | `document-retrieval` | span | `best_document`, `best_score`, all `scores` |
| `generate_answer` | `generate-answer` | **generation** | Model, prompt, answer, token counts |
| `create_embedding` | `embedding-for-documents` | span | Each embedding API call |
| `load_documents` | `load-documents` | span | Startup load of `knowledge/*.txt` |
| `cosine_similarity` | `cosine_similarity` | span | Each similarity call inside retrieval |

Env + client: see **[§1 Langfuse env and client (read this first)](#1-langfuse-env-and-client-read-this-first)** at the top of this note.

After `quit`, **`langfuse.flush()`** pushes buffered events so the last trace is not lost.

---

## 15. Full RAG map for this file

| RAG phase | In `rag.py` | Langfuse |
|-----------|-------------|----------|
| **Ingest** | `load_documents` + embed into `document_embeddings` | `load-documents`, `embedding-for-documents` at startup |
| **Retrieve** | `embed_user_question` + `retrieve_best_document` | `query-embedding`, `document-retrieval` |
| **Augment** | Build `prompt` in `answer_one_question` | Part of parent trace |
| **Generate** | `generate_answer` → `chat.completions.create` | `generate-answer` generation + tokens |
| **Observe** | `get_client()`, `@observe`, `flush` on quit | Traces in Langfuse UI |

Keyword RAG ([`../../12_RAG_Retrieval_Augmented_Generation/keyword_rag_gradio_chat.py`](../../12_RAG_Retrieval_Augmented_Generation/keyword_rag_gradio_chat.py)) matches dict keys by word. This script matches by **meaning** (embeddings + cosine).

---

## 16. Limits of this toy RAG (on purpose)

| Limit | Effect |
|-------|--------|
| Tiny corpus | No answer for France |
| Always pick top-1 | Weak matches still “win” |
| No score threshold | Off-topic queries still get a “Best document” |
| No chunking | Whole file = one vector |
| No vector DB | Everything in a Python dict in RAM |
| No hybrid keyword search | Pure cosine |
| Many `@observe` helpers | Startup + 4× `cosine_similarity` per question → busy Langfuse UI (fine for learning) |
| `openai_api_key` unused | Client reads env directly |
| No empty-corpus guard | Empty `knowledge/` → crash when indexing/scoring |

Next upgrades: [`../../12_RAG_Retrieval_Augmented_Generation/6_vector_store.md`](../../12_RAG_Retrieval_Augmented_Generation/6_vector_store.md) and LangChain Chroma notebooks in [`../../13_LANGCHAIN/`](../../13_LANGCHAIN/).

---

## 17. How to run

```bash
python rag.py
```

```bash
pip install openai python-dotenv numpy langfuse
```

Start Langfuse when you want traces in the UI: `cd ~/langfuse && podman compose up -d` → **http://localhost:3000**

Run from the directory that contains both `rag.py` and `knowledge/` (relative path `knowledge`).

**`.env` keys and how they are loaded:** [§1 Langfuse env and client (read this first)](#1-langfuse-env-and-client-read-this-first).

Embedding model is hard-coded as `text-embedding-3-small` — **not** the same as chat `MODEL_NAME`.

---

## 18. Example output (with debug prints)

Each observed function prints a line like `Observability: document-retrieval` **before** the topic-12 debug output. Order for one question (abbreviated):

```text
Observability: naive-rag-query
Observability: query-embedding
Observability: embedding-for-documents
Observability: document-retrieval
Observability: cosine_similarity
Score for mysql.txt: ...
Observability: cosine_similarity
...
Observability: generate-answer
AI : ...
```

Full sample run (current `rag.py`, with `@observe` + `Observability:` lines). Inputs: `capital of france ?` → `python` → `bye` → `quit`. Cosine scores may differ slightly on each run.

```text
python rag.py
Observability: load-documents
Observability: embedding-for-documents
Observability: embedding-for-documents
Observability: embedding-for-documents
Observability: embedding-for-documents
========================================
      My AI Assistant
========================================

You : capital of france ?
Observability: naive-rag-query
Observability: query-embedding
Observability: embedding-for-documents
Observability: document-retrieval
Observability: cosine_similarity
Score for mysql.txt: -0.03650637054102025
Observability: cosine_similarity
Score for weather.txt: 0.0604369286086797
Observability: cosine_similarity
Score for machine_learning.txt: 0.005106684060805039
Observability: cosine_similarity
Score for python.txt: 0.08780846237813957
Best document: python.txt

RAG_DOC_CONTENT: Python is a high-level programming language.

It is widely used for Artificial Intelligence,
Machine Learning,
Data Science,
Automation,
and Web Development.



AI_ASSISTANT_PROMPT: Use ONLY the Context below to answer.
If the user typed a topic or keyword (not a full question), briefly explain what it is using the Context.
If the Context truly has nothing relevant, say 'I don't know.'

RAG_Context: Python is a high-level programming language.

It is widely used for Artificial Intelligence,
Machine Learning,
Data Science,
Automation,
and Web Development.


USER_INPUT: capital of france ?
Observability: generate-answer

AI : I don't know.

You : python
Observability: naive-rag-query
Observability: query-embedding
Observability: embedding-for-documents
Observability: document-retrieval
Observability: cosine_similarity
Score for mysql.txt: 0.12791734399702934
Observability: cosine_similarity
Score for weather.txt: 0.11145577754908513
Observability: cosine_similarity
Score for machine_learning.txt: 0.12974399873159273
Observability: cosine_similarity
Score for python.txt: 0.4325355685538998
Best document: python.txt

RAG_DOC_CONTENT: Python is a high-level programming language.

It is widely used for Artificial Intelligence,
Machine Learning,
Data Science,
Automation,
and Web Development.



AI_ASSISTANT_PROMPT: Use ONLY the Context below to answer.
If the user typed a topic or keyword (not a full question), briefly explain what it is using the Context.
If the Context truly has nothing relevant, say 'I don't know.'

RAG_Context: Python is a high-level programming language.

It is widely used for Artificial Intelligence,
Machine Learning,
Data Science,
Automation,
and Web Development.


USER_INPUT: python
Observability: generate-answer

AI : Python is a high-level programming language that is widely used for various applications, including Artificial Intelligence, Machine Learning, Data Science, Automation, and Web Development.

You : bye
Observability: naive-rag-query
Observability: query-embedding
Observability: embedding-for-documents
Observability: document-retrieval
Observability: cosine_similarity
Score for mysql.txt: 0.022664642731451867
Observability: cosine_similarity
Score for weather.txt: 0.04823013356814127
Observability: cosine_similarity
Score for machine_learning.txt: 0.04436375228345078
Observability: cosine_similarity
Score for python.txt: -0.007175209061118754
Best document: weather.txt

RAG_DOC_CONTENT: Weather forecasting predicts future atmospheric conditions.

It uses temperature,
humidity,
wind speed,
and pressure.



AI_ASSISTANT_PROMPT: Use ONLY the Context below to answer.
If the user typed a topic or keyword (not a full question), briefly explain what it is using the Context.
If the Context truly has nothing relevant, say 'I don't know.'

RAG_Context: Weather forecasting predicts future atmospheric conditions.

It uses temperature,
humidity,
wind speed,
and pressure.


USER_INPUT: bye
Observability: generate-answer

AI : I don't know.

You : quit

AI  : Goodbye! Have a great day.
```

---

## 19. Explain the output

### 19.1 What the print labels mean

| Print | What it is | Code that prints it |
|-------|------------|---------------------|
| `Observability: …` | Langfuse step starting (`@observe` name) | `print("Observability: …")` in each observed function |
| `Score for …` | Cosine of user message vs each file | `retrieve_best_document` → `print(f"Score for {filename}: {score}")` |
| `Best document` | Filename that won (local only) | `print(f"Best document: {best_document}")` |
| `RAG_DOC_CONTENT` | Full text of that file | `answer_one_question` → `print(f"\nRAG_DOC_CONTENT: {rag_doc_content}")` |
| `AI_ASSISTANT_PROMPT` | Exact string sent to chat API | `print(f"\n\nAI_ASSISTANT_PROMPT: {prompt}")` |
| `AI :` | Chat model reply | main loop → `print("\nAI :", answer)` |

GPT only ever sees `AI_ASSISTANT_PROMPT` — not your folder tree.

### 19.2 Turn-by-turn

#### 19.2.1 `capital of france ?` → python.txt → “I don't know.”

| Piece | Meaning |
|-------|---------|
| All scores low (max ~0.09) | No France/Paris doc in `knowledge/` |
| Best = `python.txt` | Always pick highest score — even when weak (“best of a bad set”) |
| `RAG_DOC_CONTENT` | Python language text was copied into the prompt |
| AI: I don't know | Prompt says use **only** Context. That text has no capital of France → refuse |

**Lesson:** Off-topic questions still retrieve *some* file. Without a score threshold, the “winner” can be unrelated. Chat still refuses if Context doesn’t answer.

#### 19.2.1.1 Why Best can be `python.txt` but the answer is still “I don't know”

Because **finding a “best” file** and **answering the question** are two different steps.

**1. Retrieve (your script)**  
Cosine only asks: *which of my 4 files is closest to this question?*  
For `"capital of france ?"`, all scores are tiny. `python.txt` wins at **~0.09** — not because it knows France, but because it’s the least-bad of a bad set.

> **Best document ≠ correct document.**

**2. Generate (GPT-nano)**  
It never sees the filename. It only sees the prompt:

- Instructions: use **ONLY** Context; if nothing relevant → say I don't know  
- `RAG_Context`: text about the **Python programming language**  
- `USER_INPUT`: capital of france ?

That Context has **no Paris / France**. So it correctly says **I don't know**.

```text
Best document: python.txt     ← "closest file among 4" (weak match)
RAG_Context: Python is a...   ← what GPT actually reads
Question: capital of france?  ← not in that text
Answer: I don't know.         ← prompt working as designed
```

If it answered “Paris” from training memory, that would **break** RAG (not grounded in your docs). Refusing here is correct.

#### 19.2.2 `python` → python.txt → real answer

| Piece | Meaning |
|-------|---------|
| `python.txt` ~**0.43** | Clear winner |
| Same style of `RAG_DOC_CONTENT` | Now Context **matches** the user topic |
| AI answer | Keyword → “explain from Context” → definition |

#### 19.2.3 `bye` → weather.txt → “I don't know.”

| Piece | Meaning |
|-------|---------|
| Scores all very low | Farewell ≠ knowledge topic |
| Best = `weather.txt` | Weak winner again |
| AI: I don't know | Weather doesn’t answer “bye” |
| Not `quit` | Only `quit` exits; `bye` still runs full RAG |

#### 19.2.4 `quit` → goodbye, exit

No embed / retrieve / prompt. **`langfuse.flush()`** then `break`.

### 19.3 Score cheat-sheet from this run

| User | Best file | Best score (approx.) | Why |
|------|-----------|----------------------|-----|
| capital of france ? | python.txt | 0.09 | Off-topic; weak “winner” |
| python | python.txt | 0.43 | On-topic |
| bye | weather.txt | 0.05 | Not a knowledge query; weak “winner” |
| quit | — | — | Exit, no RAG |

Negative scores mean those vectors point somewhat opposite / unrelated — still valid cosine.

---

## 20. Deeper dives — questions and answers

Extra explanations from your “explain more” questions (same content you get in chat, kept here for revision).

### 20.1 Why is `generate_answer` a Langfuse **generation**, but everything else a **span**?

**Short answer:** Almost every `@observe` in this lab is a **span** (a timed step in the trace tree). Only the **chat** step is a **generation**, because that is Langfuse’s observation type for LLM completions — model, prompt, answer, and **tokens**.

#### What Langfuse is doing

One **trace** = one user turn (e.g. `naive-rag-query`). Inside it, **observations** nest like a tree:

| Type | Role in Langfuse | Think of it as |
|------|------------------|----------------|
| **Span** | Generic “something ran here” | A step: name, duration, optional input/output/metadata (similar to an OTel span) |
| **Generation** | **LLM completion** step | Same tree, but the UI and SDK expect **model**, **prompt/messages**, **output**, **token usage** (and often cost / evals) |

- Default `@observe(...)` → **span**.
- `@observe(..., as_type="generation")` → **generation**.

#### Why `generate_answer` is **generation**

That function is the only place that calls **`client.chat.completions.create`** — the real language-model step. After the API returns, the code calls **`langfuse.update_current_generation(...)`** with `model`, `input` (prompt), `output` (answer), and **`usage_details`** (input/output/total tokens). That API is meant for **generations**, not generic spans.

In the Langfuse UI you get an LLM-shaped node: model name, prompt preview, answer, tokens — what you want for **cost, latency, and quality** on the model itself.

```python
@observe(name="generate-answer", as_type="generation")
def generate_answer(prompt):
    ...
    langfuse.update_current_generation(
        model=CHAT_MODEL,
        input={"prompt": prompt},
        output=answer,
        usage_details={...},
    )
```

If this stayed a plain span, the trace would still show “something ran,” but you would not be using Langfuse’s **generation** fields and views the way the product expects for LLM calls.

#### Why the others are **span**

They are **app logic** or **non-chat** work. You add detail with **`update_current_span`** where it helps (e.g. retrieval scores), not `update_current_generation`.

| Step | Why **span** fits |
|------|-------------------|
| `naive-rag-query` | Parent: one question end-to-end |
| `load-documents` | Read files from disk — not an LLM |
| `embedding-for-documents` / `query-embedding` | OpenAI **embeddings** in this lab are traced as spans (you *could* treat embed APIs as generations elsewhere; here **generation = chat only**) |
| `document-retrieval` | Cosine + pick best file — local / NumPy logic |
| `cosine_similarity` | Small math helper |

- **Spans** answer: *what happened, in what order, how long, with what scores/metadata?*
- **Generation** answers: *what did the **chat model** consume and produce, and how many **tokens**?*

**One line:** **Span = any pipeline step. Generation = the LLM completion step Langfuse treats specially (model + tokens + output).** In [`rag.py`](./rag.py), that is only `generate_answer`.

See also [§14.5 Functions and SDK pieces](#145-functions-and-sdk-pieces).

### 20.2 What does `langfuse.update_current_generation(...)` do? (lines 98–107)

This block runs **inside** `generate_answer`, **after** OpenAI returns. It does **not** call the model again — it **enriches** the Langfuse **generation** observation that `@observe(name="generate-answer", as_type="generation")` already opened for this function call.

```python
answer = response.choices[0].message.content
usage = response.usage
langfuse.update_current_generation(
    model=CHAT_MODEL,
    input={"prompt": prompt},
    output=answer,
    usage_details={
        "input_tokens": usage.prompt_tokens,
        "output_tokens": usage.completion_tokens,
        "total_tokens": usage.total_tokens,
    },
)
```

#### Why “current” generation?

When Python enters `generate_answer`, the `@observe` decorator starts a **generation** observation and makes it **current** for this thread/call stack.  
`update_current_generation(...)` means: *attach these fields to **that** observation* — the same node named **`generate-answer`** under **`naive-rag-query`** in the UI.

If you called `update_current_span` here instead, you would be updating the wrong observation type (and Langfuse would not treat token/model fields as a proper LLM generation row).

#### Line by line

| Argument | What you pass | Why it matters in Langfuse |
|----------|---------------|----------------------------|
| `model=CHAT_MODEL` | e.g. `gpt-4o-mini` from `.env` (`MODEL_NAME`) | Shows which **chat** model produced the answer; needed for cost dashboards and filtering by model. |
| `input={"prompt": prompt}` | The full RAG string (instructions + `RAG_Context` + `USER_INPUT`) | **Input** panel / preview in the UI — proves what the model actually read (not the filename on disk). |
| `output=answer` | `response.choices[0].message.content` | **Output** / completion text — what the user sees as `AI : ...`. |
| `usage_details` | Token counts from `response.usage` | Langfuse uses these for **token** columns and optional **cost** estimates. |

#### Where `usage` comes from

OpenAI’s chat response includes a **`usage`** object on the same `response` as the text:

| Key in `usage_details` | OpenAI field | Meaning |
|------------------------|--------------|---------|
| `input_tokens` | `usage.prompt_tokens` | Tokens in the **prompt** (your long RAG context counts here). |
| `output_tokens` | `usage.completion_tokens` | Tokens in the **model’s reply**. |
| `total_tokens` | `usage.total_tokens` | Sum (what providers often bill on). |

Those numbers are **from OpenAI’s meter**, not calculated by Langfuse. Langfuse only **stores** them on the trace.

#### What `@observe` already captured vs this call

`@observe` on the function can record that `generate_answer` ran, timing, and default arguments. Without `update_current_generation`, the UI might show a thin generation node — missing explicit **model**, structured **input/output**, and **tokens**.

This call is the **hand-off**: “Here is exactly what we sent, what we got back, and how many tokens it cost.”

#### Order matters

1. `client.chat.completions.create(...)` — real API call.  
2. Read `answer` and `usage` from `response`.  
3. `update_current_generation(...)` — push metadata to Langfuse.  
4. `return answer` — main loop prints `AI :`.

If you `return` before `update_current_generation`, Langfuse may still get a partial generation (decorator on exit), but **without** your token counts and explicit prompt/answer fields unless the SDK inferred them.

#### Same pattern elsewhere in this file

| Function | Update API | Type |
|----------|------------|------|
| `embed_user_question` | `langfuse.update_current_span(metadata=...)` | span |
| `retrieve_best_document` | `langfuse.update_current_span(output=...)` | span |
| `generate_answer` | `langfuse.update_current_generation(...)` | **generation** |

**One line:** **`update_current_generation` = fill in the Langfuse LLM card for this chat call (model, prompt, answer, tokens) on the observation `@observe` already created.**

---

**Next:**

- **Topic 12:** [`6_vector_store.md`](../../12_RAG_Retrieval_Augmented_Generation/6_vector_store.md)
- **Topic 12:** [`cosine_similarity.md`](../../12_RAG_Retrieval_Augmented_Generation/cosine_similarity.md)
- **Chapter 25 (complete):** [`README.md`](../README.md) · [`3_langfuse_setup_with_podman.md`](../3_langfuse_setup_with_podman.md)
