# LangGraph lab — step by step (`TEST_LANGGRAPH_GRAPH.py`)

**Rule:** Step numbers in this note = `# Step N` comments in [`TEST_LANGGRAPH_GRAPH.py`](./TEST_LANGGRAPH_GRAPH.py).

**Theory:** [`1_introduction_and_building_blocks_of_langgraph.md`](../1_introduction_and_building_blocks_of_langgraph.md)  
**Gradio:** [`gradio_chatbot.md`](../../4_GRADIO/gradio_chatbot.md)

---

## Imports (top of `TEST_LANGGRAPH_GRAPH.py`)

There are **8 import lines** at the top (not “many packages” — some lines are from the **same** package). They fall into four groups.

### Summary table

| Import | Package | Used in step | Why we need it |
|--------|---------|--------------|----------------|
| `import random` | Python stdlib | **3** | Fake assistant: `random.choice(nouns)` |
| `from typing import Annotated` | Python stdlib | **1**, **9** | `State` field metadata (`add_messages`); `shout` demo type hint |
| `import gradio as gr` | `gradio` | **11** | Browser chat UI (`gr.ChatInterface(...).launch()`) |
| `from dotenv import load_dotenv` | `python-dotenv` | — (setup) | Read `.env` from repo root — same habit as other AI_LEARNING labs; **this file does not call OpenAI yet** |
| `from langgraph.graph import END, START, StateGraph` | `langgraph` | **2**, **4**, **5** | `StateGraph`, graph entry `START`, exit `END`, edges |
| `from langgraph.graph.message import add_messages` | `langgraph` | **1** | Reducer: append messages in `State`, don’t replace whole list |
| `from pydantic import BaseModel` | `pydantic` | **1** | Define `class State(BaseModel): ...` |

### Lazy imports (inside functions — not at top)

| Import | Where | Why not at top? |
|--------|--------|-----------------|
| `IPython.display` / `get_ipython` | Step **10** `maybe_show_graph_png()` | Only for notebooks; plain `python` script often has no IPython |

### What we do **not** import (yet)

| Not imported | Reason |
|--------------|--------|
| `langchain_openai` / `ChatOpenAI` | No real LLM in this lab — node uses `random` |
| `openai` | Same — add in a later step when node calls a model |

### One-line mental map

```text
stdlib     → random words + type hints
dotenv     → .env file (convention for the course)
pydantic   → State backpack shape
langgraph  → graph + add_messages + START/END
gradio     → chat website
```

`pip install langgraph pydantic python-dotenv gradio` is enough for this project (`langgraph` depends on `langchain-core`).

---

## Three phases (when does code run?)

| Phase | Steps | When it runs |
|-------|-------|----------------|
| **A — Build graph** | 1 → 5 | When Python **loads** the file (before `main`, before browser) |
| **B — Chat** | 6 → 8 | Step 7’s function runs **each Gradio Send**; Step 8 is **inside** `invoke` |
| **C — Startup** | 9 → 11 | **Once** when you run `python TEST_LANGGRAPH_GRAPH.py` |

```text
python TEST_LANGGRAPH_GRAPH.py
  │
  │  (already happened at import: Steps 1–5, function defs for 6–7, 10)
  │
  ├─ Step 9   shout("hello")
  ├─ Step 10  maybe_show_graph_png()
  └─ Step 11  gr.ChatInterface(...).launch()  ──► browser open
            │
            └── each Send ──► Step 7 chat() ──► Step 8 inside invoke
```

---

## From `if __name__ == "__main__"`: what runs, who calls it

Python runs a file **top to bottom**. `__main__` is only the **last** part. Most steps are **not** inside `__main__`.

### Timeline (one `python TEST_LANGGRAPH_GRAPH.py`)

| Order | What runs | Steps | Who triggers it |
|-------|-----------|-------|-----------------|
| **1** | `import` / `load_dotenv` | — | Python loading the file |
| **2** | `class State` | **1** | Python (defines the type) |
| **3** | `graph_builder = StateGraph(...)` | **2** | Python |
| **4** | `def our_first_node` | **3** | Python (**defines** function; body **not** run) |
| **5** | `add_node`, `add_edge` | **3**, **4** | Python |
| **6** | `graph = compile()` | **5** | Python — graph is ready |
| **7** | `def get_text`, `def chat`, `def shout`, `def maybe_show_graph_png` | **6**, **7**, **9**, **10** | Python (**defines** only; bodies **not** run) |
| **8** | `shout("hello")` | **9** | **`__main__`** — first line you “start” |
| **9** | `maybe_show_graph_png()` | **10** | **`__main__`** |
| **10** | `gr.ChatInterface(fn=chat)` | **11a** | **`__main__`** — stores pointer to `chat`; **does not call `chat`** |
| **11** | `.launch()` | **11b** | **`__main__`** — web server; terminal **blocks** |
| **12+** | User clicks **Send** in browser | **7** → **8** → **3** | **Gradio** calls `chat(message, history)` |

```text
FILE LOAD (automatic, before __main__)
══════════════════════════════════════
  Step 1  class State
  Step 2  graph_builder = StateGraph(State)
  Step 3  def our_first_node ...     ← registered, not executed
          add_node("first_node", ...)
  Step 4  add_edge START / END
  Step 5  graph = compile()         ← graph.invoke is ready
  Step 6  def get_text ...           ← defined only
  Step 7  def chat ...               ← defined only

__main__ (runs once when you start the script)
══════════════════════════════════════
  Step 9   shout("hello")             ← CALL: prints HELLO
  Step 10  maybe_show_graph_png()     ← CALL: PNG / Mermaid
  Step 11  ChatInterface(fn=chat)     ← register chat for later
           .launch()                  ← server on; WAIT for browser

BROWSER (many times, while server runs)
══════════════════════════════════════
  Gradio  chat("your text", history)   ← CALL Step 7
            └─ get_text()             ← Step 6 inside chat
            └─ graph.invoke(state)    ← Step 8
                  └─ our_first_node() ← Step 3 body runs HERE
            └─ return string to UI
```

### The three lines in `__main__` (lines 145–154)

```python
if __name__ == "__main__":
    shout("hello")                    # Step 9  — direct CALL by your script
    maybe_show_graph_png()            # Step 10 — direct CALL by your script
    gr.ChatInterface(fn=chat).launch()  # Step 11 — see below
```

| Line | Executes now? | What happens |
|------|----------------|--------------|
| `shout("hello")` | **Yes** | Runs Step 9 function body immediately |
| `maybe_show_graph_png()` | **Yes** | Runs Step 10; uses `graph` from Step 5 |
| `ChatInterface(fn=chat)` | **Yes** | Builds Gradio app; **`fn=chat` means “use this later”** — like giving Gradio your phone number, not calling you yet |
| `.launch()` | **Yes** | Opens HTTP server; **waits**; when user Sends, **Gradio** dials `chat()` |

### Why Steps 1–5 never appear in `__main__`

They are **top-level statements** (not inside functions). Python always runs them **once** when the file loads. By the time you reach `if __name__ == "__main__"`, `graph` already exists.

### Why Step 6 is never in `__main__`

`get_text` is only called **from inside** `chat` (Step 7). You never write `get_text(...)` in `main`.

### Why Step 3 body is not in `__main__`

`our_first_node` is only called by **LangGraph** during **Step 8** (`invoke`). Neither you nor Gradio call it by name.

### `fn=chat` without parentheses

```python
gr.ChatInterface(fn=chat)   # correct — pass the function object
gr.ChatInterface(fn=chat()) # WRONG — would call chat immediately at startup
```

Gradio will call `chat(message, history)` for you on each Send.

---

## Master step table (same as code)

| Step | Phase | What | Code (approx. lines) |
|------|-------|------|----------------------|
| **1** | A | Define `State` + `add_messages` ([Why Pydantic?](#why-pydantic-basemodel)) | `class State` |
| **2** | A | `StateGraph(State)` builder | `graph_builder = ...` |
| **3** | A | Node function + `add_node` | `our_first_node`, `add_node` |
| **4** | A | Edges START → node → END | `add_edge` × 2 |
| **5** | A | `compile()` → `graph` | `graph = graph_builder.compile()` |
| **6** | B | `get_text` helper | `def get_text` |
| **7** | B | `chat` — build state, call `invoke`, return reply | `def chat` |
| **8** | B | LangGraph walk **inside** `graph.invoke` | (no separate function) |
| **9** | C | `shout` demo | `shout("hello")` in `__main__` |
| **10** | C | Graph PNG / Mermaid | `maybe_show_graph_png()` |
| **11** | C | Start Gradio server | `gr.ChatInterface(fn=chat).launch()` |

---

## Step 1 — Define `State`

**Phase A · runs at file load**

```python
class State(BaseModel):
    messages: Annotated[list, add_messages]
```

| Idea | Plain English |
|------|----------------|
| `State` | The **backpack** passed between graph steps |
| `messages` | Chat turns: user / assistant |
| `add_messages` | **Rule:** when a node adds messages, **append** them; do not wipe the list |

You are not running the graph yet — only declaring what data looks like.

### Why Pydantic? (`BaseModel`)

**Pydantic is not required for LangGraph.** It is used here to describe **`State`** — what fields exist and what types they should have.

#### What problem it solves

The graph constantly passes one object: **state**. Every node reads it and returns updates. You want a clear contract:

```text
State must have:  messages  (a list)
```

Without a schema, you might typo `message` vs `messages` or pass a string where a list is expected — bugs show up deep inside `invoke`, hard to debug.

#### What `BaseModel` does in this lab

| Feature | How you see it here |
|---------|---------------------|
| **Declare fields** | `messages: Annotated[list, add_messages]` — one named field |
| **Construct state** | `State(messages=[{"role": "user", "content": "Hi"}])` in Step 7 |
| **Validation** | Pydantic checks types when you build `State(...)` (e.g. `messages` should be a list) |
| **Works with LangGraph** | `StateGraph(State)` knows which keys to merge between nodes |

Pydantic does **not** generate the random reply and does **not** power Gradio. It only shapes **data** going through the graph.

#### Pydantic vs `TypedDict` (intro chapter used this)

Chapter intro [`1_introduction_and_building_blocks_of_langgraph.md`](../1_introduction_and_building_blocks_of_langgraph.md) uses:

```python
class State(TypedDict):
    graph_state: str
```

| | **TypedDict** | **Pydantic `BaseModel`** |
|---|----------------|---------------------------|
| **Style** | “Dict with fixed keys” | “Small data class” |
| **LangGraph** | Supported | Supported |
| **Validation** | Mostly static (type checker); little runtime checking | Runtime checks when you create `State(...)` |
| **Common in** | Simple demos, one string field | Chat graphs, agents, tutorials with `messages` |

This project uses **Pydantic** because the pattern matches **chat message lists** and many LangGraph + LangChain examples use the same style. You could rewrite Step 1 as `TypedDict` and the graph would still work with small changes.

#### Same step in two syntaxes (for comparison only)

**This file (Pydantic):**

```python
class State(BaseModel):
    messages: Annotated[list, add_messages]

state = State(messages=[{"role": "user", "content": "Hi"}])
```

**TypedDict equivalent (not in this `.py`):**

```python
from typing_extensions import TypedDict

class State(TypedDict):
    messages: Annotated[list, add_messages]

state = {"messages": [{"role": "user", "content": "Hi"}]}
```

Nodes can return either partial dicts or a `State` instance; LangGraph merges into the schema you gave `StateGraph(...)`.

#### After `invoke`, why is result a `dict`?

In Step 7 you write:

```python
result = graph.invoke(state)
last = result["messages"][-1]
```

You passed a **Pydantic** `State` in, but LangGraph often returns a **plain dict** (with LangChain `HumanMessage` / `AIMessage` inside `messages`). That is normal. Pydantic defined the **input shape** and merge rules; the runtime output is still easy to use as a dict.

#### Do you need `pip install pydantic`?

Yes for this script. **`langgraph` already depends on it**, so it is usually installed with `pip install langgraph`.

---

## Step 2 — Create graph builder

```python
graph_builder = StateGraph(State)
```

Empty graph container: “all nodes will read and write **`State`**.”

---

## Step 3 — Register the node (`our_first_node`)

A **node** is a normal Python function. LangGraph runs it when execution reaches that point on the graph (Step 8). You write **what happens in one step**; LangGraph handles **when** to call it.

**Two parts in code:** (1) define `our_first_node`, (2) `add_node("first_node", our_first_node)`.

---

### Line by line — the function (lines 66–69)

```python
def our_first_node(old_state: State) -> State:
```

| Part | Meaning |
|------|---------|
| `our_first_node` | Any name you choose — this is **your** worker function |
| `old_state: State` | **Input:** the full state **at the moment** this node runs (backpack with `messages`) |
| `-> State` | **Output:** you return a `State` object (or a partial update in the same shape) |

**Who calls it?** Only **LangGraph** during `graph.invoke` (Step 8). Not `main`, not Gradio, not you.

---

```python
    reply = f"{random.choice(nouns)} are {random.choice(adjectives)}"
```

| Part | Meaning |
|------|---------|
| `random.choice(nouns)` | Pick one word from the list at top of file (e.g. `"Penguins"`) |
| `random.choice(adjectives)` | Pick one adjective (e.g. `"moody"`) |
| `reply` | One string, e.g. `"Penguins are moody"` |

This lab uses random text instead of an LLM. In a later lab this line becomes something like “call `ChatOpenAI` with `old_state.messages`.”

**This demo ignores `old_state`.** You could read the user’s text with:

```python
# optional — not in the .py file yet
last_user = old_state.messages[-1]
```

That would let the reply depend on what the user typed.

---

```python
    return State(messages=[{"role": "assistant", "content": reply}])
```

| Part | Meaning |
|------|---------|
| `"role": "assistant"` | Chat format: this turn is from the **bot**, not the user |
| `"content": reply` | The text Gradio will show after Step 7 returns |
| **List with one dict** | You return **only the new message**, not the whole conversation |

**Common confusion:** “If I only return the assistant message, where did the user message go?”

The user message is **already** in `old_state` when this node runs. Step 1 attached **`add_messages`** to `messages`. LangGraph **merges**:

```text
BEFORE node:  messages = [ user: "Hi" ]
NODE returns: messages = [ assistant: "Eels are haunted" ]   ← only this in return
AFTER merge:  messages = [ user: "Hi", assistant: "Eels are haunted" ]
```

If you returned **both** user and assistant in one list without understanding reducers, you could duplicate messages in bigger graphs — the pattern is: **return only what this step adds**.

---

```python
graph_builder.add_node("first_node", our_first_node)
```

| Argument | Meaning |
|----------|---------|
| `"first_node"` | **Name** on the diagram and in edges (`Step 4` uses this string) |
| `our_first_node` | **Function object** — no `()` — “when this node runs, call this function” |

Still **does not run** the function. Registration only.

---

### When this code runs vs when it is defined

| Moment | What happens to `our_first_node` |
|--------|----------------------------------|
| File load, `def our_first_node` | Python **stores** the function; body **not** executed |
| `add_node(...)` | LangGraph **records** the link name → function |
| User clicks Send | `chat` → `invoke` → LangGraph **calls** `our_first_node(old_state)` **once** per Send |

---

### Picture: data in and out of the node (one Send)

```text
Step 7 builds:
  old_state.messages = [ {role: user, content: "Explain nodes"} ]
              │
              ▼
      our_first_node(old_state)
              │
              │  (demo ignores user text)
              │  reply = "Muffins are sarcastic"
              ▼
      return State(messages=[ {role: assistant, content: reply} ])
              │
              ▼  add_messages (Step 1)
      final.messages = [ user turn, assistant turn ]
```

---

### Later: same shape, real LLM

The **signature stays the same** — only the middle of the function changes:

```python
def our_first_node(old_state: State) -> State:
    # model reads old_state.messages ...
    answer = "..."  # from ChatOpenAI
    return State(messages=[{"role": "assistant", "content": answer}])
```

---

Defining the function does **not** run it. It runs later inside **Step 8**.

---

## Step 4 — Add edges

```python
graph_builder.add_edge(START, "first_node")
graph_builder.add_edge("first_node", END)
```

```text
START ──► first_node ──► END
```

This **is** your control flow — no `if` chain in `chat()` for ordering.

---

## Step 5 — Compile

```python
graph = graph_builder.compile()
```

| Before | After |
|--------|--------|
| `graph_builder` = blueprint | `graph` = callable with `.invoke(state)` |

**End of Phase A.** Graph is ready; Gradio is not open yet.

---

## Step 6 — `get_text` helper

**Phase B · function defined at load; used from Step 7**

Gradio 6 may pass a string or structured parts. This returns one plain string.

```python
user_text = get_text(message)
```

---

## Step 7 — `chat` (Gradio → LangGraph → Gradio)

Gradio calls this on **every Send**:

```python
def chat(message, history):
    user_text = get_text(message)           # Step 6
    state = State(messages=[{"role": "user", "content": user_text}])
    result = graph.invoke(state)          # triggers Step 8
    last = result["messages"][-1]
    return last.content
```

| Line | What |
|------|------|
| `history` | Filled by Gradio; **not used** in this lab (each turn is one user message only) |
| `State(messages=[user])` | Backpack with **one** user turn |
| `graph.invoke(state)` | “Run the compiled recipe once” → **Step 8** |
| `return last.content` | Assistant text back to the browser |

---

## Step 8 — What happens inside `graph.invoke` (no extra function in file)

This is **not** a separate block in `.py` — LangGraph does it when Step 7 calls `invoke`.

```text
invoke receives State with [user message]
        │
        ▼
   ┌─────────┐
   │  START  │
   └────┬────┘
        │ Step 4 edge
        ▼
   our_first_node(old_state)     ← Step 3 function runs here
        │
        │ returns assistant message
        │ add_messages merges: [user] + [assistant]
        ▼
   ┌─────────┐
   │   END   │
   └────┬────┘
        ▼
return result dict to Step 7
```

**Concrete merge (Step 1 + Step 8 together):**

| Moment | `messages` |
|--------|------------|
| Enter `invoke` | `[user: "Hello"]` |
| Node returns | `[assistant: "Penguins are moody"]` (alone) |
| After `add_messages` | `[user: "Hello", assistant: "Penguins are moody"]` |

---

## Step 9 — `shout` demo

**Phase C · once at startup**

```python
shout("hello")  # prints HELLO
```

Not part of LangGraph. Optional warm-up; safe to remove.

---

## Step 10 — Graph picture

```python
maybe_show_graph_png()  # → langgraph_graph.png or Mermaid text
```

Shows the same **Step 4** shape: START → first_node → END. Does not affect chat.

---

## Step 11 — Launch Gradio

```python
gr.ChatInterface(fn=chat).launch()
```

| Item | Detail |
|------|--------|
| `fn=chat` | Step 7 runs on each Send |
| Gradio **6.x** | No `type="messages"` (causes `TypeError`) |
| Blocks | Terminal stays running until Ctrl+C |

---

## One Send — all steps in order

You type **Hi** and click Send. Only **7** and **8** run again; Steps 1–5 already happened at import.

```text
Step 7  Gradio → chat("Hi", history)
Step 6  get_text → "Hi"
Step 7  State(messages=[{user, "Hi"}])
Step 8  invoke → START → our_first_node → END → merged messages
Step 7  return "Bananas are haunted" (example)
        Gradio shows assistant bubble
```

```mermaid
sequenceDiagram
  participant G as Gradio
  participant S7 as Step 7 chat
  participant S8 as Step 8 invoke
  participant N as Step 3 our_first_node

  G->>S7: message
  S7->>S7: Step 6 get_text
  S7->>S8: graph.invoke(State)
  S8->>N: first_node
  N-->>S8: assistant State
  S8-->>S7: final messages
  S7-->>G: reply string
```

---

## Who calls whom (common confusion)

| Call | Caller |
|------|--------|
| `our_first_node(...)` | **LangGraph** during Step 8 only |
| `graph.invoke(...)` | **Your `chat`** (Step 7) |
| `chat(...)` | **Gradio** on Send |
| `shout(...)` | **You** in Step 9 only |

You never write `our_first_node(state)` inside `chat`.

---

## Requirements and run

```bash
pip install langgraph langchain-core pydantic python-dotenv gradio
python TEST_LANGGRAPH_GRAPH.py
```

No OpenAI key needed (random replies).

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `TypeError` on `type=` | Step 11: use `gr.ChatInterface(fn=chat).launch()` only |
| Steps 1–5 vs 9–11 mixed up | 1–5 at **import**; 9–11 in `__main__` **once** |
| No memory between Sends | By design: Step 7 ignores `history` |
| Want real answers | Change **Step 3** body to call `ChatOpenAI` |

---

## What to try next

| Change | Touches step |
|--------|----------------|
| Second node in chain | Steps 3–4 |
| Branching | Step 4 → `add_conditional_edges` |
| Use Gradio `history` | Step 7 |
| LLM reply | Step 3 |

**Next lab:** [`gradio_gpt_chat_langgraph.md`](../PROJECT_2_TEST_LANGGRAPH/gradio_gpt_chat_langgraph.md) — replace random node with `ChatOpenAI`.

Course index: [`../../README.md`](../../README.md#topic-28-highlight).