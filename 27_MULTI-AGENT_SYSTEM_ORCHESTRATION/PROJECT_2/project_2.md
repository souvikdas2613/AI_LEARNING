# Intelligent manager loop, shared state, and revision

Terminal **multi-agent system** with a **Manager LLM** that picks the next worker on each turn. Unlike [`PROJECT_1`](../PROJECT_1/project_1.md) (fixed research → code → review), this lab can **loop**: the reviewer returns structured JSON, and the coding agent may **revise** the solution until approval or a revision cap.

Companion (simpler pipeline): [`project_1.md`](../PROJECT_1/project_1.md).

This note is the **living study guide** for PROJECT_2: code flow, design choices, and Q&A from working through the lab are kept here (not only in chat).

---

## What these files teach

| File | Role | LLM? |
|------|------|------|
| [`main.py`](./main.py) | Banner, `input`, print research / code / review | No |
| [`manager.py`](./manager.py) | `while` loop: `choose_worker` → dispatch agent → update `state` | **Yes — Manager LLM** each iteration |
| [`state.py`](./state.py) | `create_state(task)` — one dict for the whole run | No |
| [`research_agent.py`](./research_agent.py) | `research(task)` | **Yes** (when manager picks `research`) |
| [`write_code_agent.py`](./write_code_agent.py) | `write_code(task, research, feedback="")` | **Yes** (when manager picks `coding`) |
| [`reviewer_agent.py`](./reviewer_agent.py) | `review(task, code)` → `dict` with `status` / `feedback` | **Yes** (when manager picks `review`) |

There are **no classes** in this project — only functions and a plain `dict` as shared memory.

**Entry point:** [`main.py`](./main.py) only — one task per run through the manager loop and real OpenAI agent modules in this folder.

---

## PROJECT_1 vs PROJECT_2

| | PROJECT_1 | PROJECT_2 |
|--|-----------|-----------|
| Who picks the next step? | Python only — always the same order | **Manager LLM** (`choose_worker`) |
| Loop | One pass, then exit | `while True` until `finish` or revision cap |
| Reviewer output | Free-text string | **JSON** `{"status": "approved" \| "needs_revision", "feedback": "..."}` |
| Coding agent | `write_code(task, research)` | Same + optional **feedback** from last review |
| Shared memory | None (pass strings between calls) | **`state` dict** (`task`, `research`, `code`, `review`, `history`, `revision_count`) |
| LLM calls per task | Always **3** | **Variable** (≥ 3; more if revisions) |

```text
PROJECT_1                          PROJECT_2
────────────────────────────       ────────────────────────────────────
Python: research → code → review   Loop:
                                   Manager LLM → research | coding | review | finish
                                   state dict updated each step
```

---

## Requirements

```bash
pip install openai python-dotenv
```

Use the **same OpenAI variables as PROJECT_1**:

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4.1-nano
```

| Variable | Used for |
|----------|----------|
| `OPENAI_API_KEY` | `OpenAI(api_key=...)` in `manager.py` and each agent file |
| `OPENAI_MODEL` | Primary model name (falls back to `MODEL_NAME`, then `gpt-4.1-mini`) |

**Not used in this lab:** `BASE_URL`, `API_KEY`, `MODEL` (Ollama-style names). Default OpenAI API host — no `base_url=`.

`load_dotenv` order (same pattern as PROJECT_1):

1. `Path(__file__).resolve().parents[2] / ".env"` — `PROJECT_2` → `27_MULTI-AGENT_…` → `AI_LEARNING/AI_LEARNING/.env` if you create it there  
2. `load_dotenv()` — optional override from a `.env` in your current working directory

---

## How to run

```bash
python main.py
```

1. Banner **INTELLIGENT MULTI-AGENT SYSTEM** prints.  
2. Enter a task (e.g. `Write a prime number checker with unit-test-friendly design`).  
3. Watch `Manager selected: research` / `coding` / `review` / `finish` — one line **per loop iteration**.  
4. Final blocks: **RESEARCH**, **CODE**, **REVIEW** (review shows `Status:` and `feedback` when the reviewer returned JSON).

On a **minimal** path (research → coding → review → finish), expect **7** LLM calls: the Manager runs `choose_worker` **once per loop** (4×) plus three worker agents (3×). Revisions add more coding + review + manager rounds.

At `Enter your task:` type any coding-style request (e.g. `Write a Python function that checks if a number is prime`).

---

## Picture: one run

```text
                 you type a task
                        │
                        ▼
                  create_state(task)
                        │
                        ▼
              ┌─────────────────────┐
              │  while True:        │
              │  choose_worker()    │◄── Manager LLM (#0 each loop)
              │       │             │
              │   research / coding / review / finish
              │       │             │
              │   update state      │
              └───────┬─────────────┘
                      │ finish or max revisions
                      ▼
                 return state
                      │
                      ▼
              main prints sections
```

---

## `state.py` — shared memory

```python
def create_state(task):
    return {
        "task": task,
        "research": "",
        "code": "",
        "review": "",
        "history": [],
        "revision_count": 0,
    }
```

| Key | Meaning |
|-----|---------|
| `task` | Original user string; never overwritten |
| `research` | Text from research agent |
| `code` | Text from coding agent (may be rewritten on revision) |
| `review` | `""` after a new coding pass; otherwise a **dict** from `json.loads` |
| `history` | List of worker names run so far (`"research"`, `"coding"`, `"review"`) |
| `revision_count` | Incremented **each time** coding runs (includes the first draft) |

This is the only place “memory” lives — there is still **no** multi-turn chat history sent to OpenAI; each worker call is a fresh prompt.

---

## `manager.py` — orchestration + Manager LLM

### `choose_worker(state)`

Builds one large user message with the full `state` (task, research, code, review JSON, history, revision counts) and the decision rules from the prompt.

Returns one of: `research`, `coding`, `review`, `finish`.

The implementation also scans the model reply for those keywords so a reply like `coding.` still maps to `coding`.

### `run_manager(task)`

| Worker | Action |
|--------|--------|
| `research` | `state["research"] = research(state["task"])` |
| `coding` | If `revision_count >= MAX_REVISIONS` (3), stop. Else pass reviewer `feedback` into `write_code`, clear `state["review"]`, increment `revision_count` |
| `review` | `state["review"] = review(...)` (dict) |
| `finish` | Break loop |

`MAX_REVISIONS = 3` limits how many times **coding** may run; the manager prompt also tells the LLM to choose `finish` when the cap is reached.

---

## Agent files — same OpenAI setup as PROJECT_1

Each of `research_agent.py`, `write_code_agent.py`, `reviewer_agent.py`, and `manager.py` starts with:

```python
load_dotenv(Path(__file__).resolve().parents[2] / ".env")
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("OPENAI_MODEL") or os.getenv("MODEL_NAME") or "gpt-4.1-mini"
```

That replaces the old `BASE_URL` / `API_KEY` / `MODEL` pattern — use the same `OPENAI_*` / `MODEL_NAME` keys as PROJECT_1 and your shared `.env`.

### `write_code_agent.write_code(task, research, feedback="")`

Same role as PROJECT_1, plus **Previous Reviewer Feedback** in the prompt when the manager runs a revision pass.

### `reviewer_agent.review(task, code)`

Returns a **Python dict** (parsed JSON), not a string. Expected shape:

```json
{"status": "approved", "feedback": "..."}
```

or

```json
{"status": "needs_revision", "feedback": "..."}
```

If the model returns invalid JSON, `json.loads` will raise — there is no repair step in this lab.

---

## `main.py` — why it exists and what it does

`manager.py` is the **engine** (loop + dispatch). `main.py` is the **entry point** you run in the terminal:

| Responsibility | Where |
|----------------|--------|
| Read the user’s task | `main.py` → `input()` |
| Run orchestration | `main.py` → `run_manager(task)` in `manager.py` |
| Show final output in readable sections | `main.py` prints RESEARCH / CODE / REVIEW |

Without `main.py`, you would still have importable modules, but no single script that ties **prompt → manager → pretty print**. The `if __name__ == "__main__":` guard means `python main.py` runs the demo; `import main` from another file does not auto-run it.

**Code flow (line by line):**

```text
main.py
  │
  ├─ banner prints (no API yet)
  ├─ task = input(...)
  ├─ state = run_manager(task)     ← all Manager + worker LLM calls happen here
  │     manager.run_manager
  │       create_state(task)
  │       while True:
  │         choose_worker(state)   ← Manager LLM
  │         research | write_code | review | break on finish
  │       return state dict
  │
  └─ print state["research"], state["code"], state["review"]
        review: if dict → Status + feedback lines
```

`main.py` has **no** LLM imports. It never calls OpenAI directly.

---

## How steps run (one at a time)

Each manager or worker step **waits** for its OpenAI response before the next step starts. Later steps use strings saved in `state` (coding reads research; review reads code).

Typical order (the Manager LLM can choose differently in theory, but dependencies usually keep this shape):

```text
research  →  write_code  →  review  →  (optional write_code again)  →  review  →  finish
```

Every call is a fresh prompt — there is no shared chat thread across agents.

---

## File naming — `write_code_agent.py`

| File | Exported function | Naming rule |
|------|-------------------|-------------|
| `research_agent.py` | `research()` | file stem matches function |
| `write_code_agent.py` | `write_code()` | file stem matches function |
| `reviewer_agent.py` | `review()` | “reviewer” matches prompt persona |

[`PROJECT_1`](../PROJECT_1/project_1.md) still uses `coding_agent.py` with `write_code()` inside — fine for that simpler lab. PROJECT_2 renamed the file so **module name ↔ function name** is obvious when you read `from write_code_agent import write_code` in `manager.py`.

**Manager prompt vs file name:** `choose_worker` still returns the worker keyword `coding` (not `write_code`). That word is part of the Manager’s decision vocabulary in the prompt. Python dispatches with `elif worker == "coding":` and then calls `write_code(...)`.

---

## `.env` — which file is loaded?

Same pattern as PROJECT_1 in every agent file and `manager.py`:

1. `AI_LEARNING/AI_LEARNING/.env` via `parents[2]` from any `PROJECT_2/*.py` file  
2. Then `load_dotenv()` for a `.env` in your **current working directory** (overrides / fills missing keys)

| Variable | Role |
|----------|------|
| `OPENAI_API_KEY` | API authentication |
| `OPENAI_MODEL` | Preferred model |
| `MODEL_NAME` | Fallback if `OPENAI_MODEL` unset |
| (default) | `gpt-4.1-mini` if neither model var is set |

This lab does **not** use `BASE_URL`, `API_KEY`, or `MODEL` (local/Ollama-style names).

---

## Design lessons (and limitations)

| Idea | In this code |
|------|----------------|
| LLM as router | Manager picks the next worker from **rules + state snapshot** |
| Revision loop | Reviewer `needs_revision` → coding with feedback → review again |
| Deterministic guardrails | `MAX_REVISIONS`, keyword parsing on manager output |
| Risk | Manager LLM can ignore rules; Python only hard-stops on revision count |
| Risk | Reviewer JSON must be valid; no `try/except` wrapper |
| Duplicate clients | Four `OpenAI()` instances at import (manager + 3 agents) — same as PROJECT_1’s triple client pattern, plus one for the manager |

---

## Optional extensions (not implemented)

- Hard-code the first steps (research → coding → review) and use the Manager LLM only for revisions / finish  
- Parse reviewer output with `json.loads` inside `try/except` and retry once  
- Single shared `llm_config.py` module to avoid four copies of `load_dotenv` / `client` / `MODEL`