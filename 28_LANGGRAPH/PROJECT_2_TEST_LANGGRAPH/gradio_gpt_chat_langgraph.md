# Project 2 — GPT chat inside LangGraph (`GRADIO_GPT_CHAT_LANGGRAPH.py`)

**Your file** defines **Steps 1–5** in comments (LangGraph build). The **Gradio** pieces (`chat` + `launch`) are at the bottom — this note labels them **Steps 6–8** so the flow is easy to follow (those numbers are **not** in the `.py` yet).

| Lab | Node name | What the node does |
|-----|-----------|---------------------|
| PROJECT_1 | `our_first_node` | Random words |
| **PROJECT_2** | `chatbot_node` | `llm.invoke(old_state.messages)` → OpenAI |

**Prior lab:** [`test_langgraph_graph.md`](../PROJECT_1_TEST_LANGGRAPH/test_langgraph_graph.md)  
**Theory:** [`1_introduction_and_building_blocks_of_langgraph.md`](../1_introduction_and_building_blocks_of_langgraph.md)

---

## Flow diagram (end-to end)

```mermaid
flowchart TB
  subgraph file_load [When Python loads the file — Steps 1–5]
    S1[Step 1: class State]
    S2[Step 2: StateGraph builder]
    S3[Step 3: llm + chatbot_node + add_node]
    S4[Step 4: add_edge START and END]
    S5[Step 5: compile graph]
    S1 --> S2 --> S3 --> S4 --> S5
  end

  subgraph file_load2 [Same load — define chat, not called yet]
    S6def[Step 6: def chat ...]
  end

  subgraph run_script [When you run the script — Step 8]
    S8[ChatInterface.launch]
  end

  subgraph each_send [Each Send in browser — Step 6 body + Step 7]
    G[Gradio calls chat]
    INV[graph.invoke]
    NODE[chatbot_node + OpenAI]
    G --> INV --> NODE
  end

  file_load --> file_load2
  file_load2 --> run_script
  S8 --> each_send
```

### Graph only (Step 4 edges; Step 7 runs this inside `invoke`)

```text
  START
    │
    ▼
  chatbot     ← chatbot_node → llm.invoke(old_state.messages)
    │
    ▼
  END
```

```mermaid
flowchart LR
  START --> chatbot --> END
```

### One message — sequence

```mermaid
sequenceDiagram
  participant U as Browser
  participant Gr as Gradio
  participant C as chat Step 6
  participant LG as graph.invoke Step 7
  participant N as chatbot_node Step 3
  participant OAI as OpenAI API

  U->>Gr: Send
  Gr->>C: chat(user_input, history)
  C->>LG: invoke(State with user message)
  LG->>N: chatbot_node(old_state)
  N->>OAI: llm.invoke(messages)
  OAI-->>N: AIMessage
  N-->>LG: State(messages=[response])
  LG-->>C: result dict
  C-->>Gr: last message .content
  Gr-->>U: assistant bubble
```

---

## When things run (timeline)

| Order | What | Step | Who runs it |
|-------|------|------|-------------|
| 1 | `load_dotenv`, imports | — | Python |
| 2 | `class State` | **1** | Python (define) |
| 3 | `graph_builder = StateGraph(...)` | **2** | Python |
| 4 | `OPENAI_MODEL` / `llm`, `def chatbot_node`, `add_node` | **3** | Python (`chatbot_node` body **not** run) |
| 5 | `add_edge` × 2 | **4** | Python |
| 6 | `graph = compile()` | **5** | Python |
| 7 | `def chat` | **6** | Python (define only) |
| 8 | `ChatInterface(...).launch()` | **8** | Python — server starts, **blocks** |
| 9+ | User Send | **6–7** | Gradio calls `chat` → `invoke` → **Step 3** node |

There is **no** `if __name__ == "__main__"`: **lines 59–60** run when you `python GRADIO_GPT_CHAT_LANGGRAPH.py` (top-level after `def chat`).

---

## Imports (your file as-is)

| Import | In your `.py` | Used? |
|--------|----------------|-------|
| `Annotated` | yes | Step 1 `State` |
| `StateGraph`, `START`, `END` | yes (duplicate import lines 3 and 8) | Steps 2, 4, 5 |
| `add_messages` | yes (duplicate lines 4 and 9) | Step 1 |
| `os` | yes | `OPENAI_MODEL` / `MODEL_NAME` after `load_dotenv` |
| `load_dotenv` | yes | loads `.env` (`OPENAI_API_KEY`, model) |
| `IPython.display` | yes | **Not used** in this file (safe to remove later) |
| `gradio as gr` | yes | Step 8 |
| `ChatOpenAI` | yes | Step 3 `llm` |
| `BaseModel` | yes | Step 1 |
| `random` | yes | **Not used** in this file (leftover from a template) |

**Need for run:** `OPENAI_API_KEY` in [`.env`](../../). Model: `OPENAI_MODEL` or `MODEL_NAME`, else default **`gpt-4o-mini`** (same pattern as topics 18 / 27).

```bash
pip install langgraph langchain-openai pydantic python-dotenv gradio
```

---

## Step 1 — Define `State` (matches comment in code)

```python
class State(BaseModel):
    messages: Annotated[list, add_messages]
```

| Piece | Meaning |
|-------|---------|
| `messages` | Chat list flowing through the graph |
| `add_messages` | New turns **append**; returning only the assistant line does not delete the user line |

See Project 1 MD → **Why Pydantic?** Same idea here.

---

## Step 2 — Graph builder

```python
graph_builder = StateGraph(State)
```

Empty graph bound to your `State` type.

---

## Step 3 — LLM + node + `add_node` (matches comment in code)

```python
OPENAI_MODEL = os.getenv("OPENAI_MODEL") or os.getenv("MODEL_NAME") or "gpt-4o-mini"
llm = ChatOpenAI(model=OPENAI_MODEL)

def chatbot_node(old_state: State) -> State:
    response = llm.invoke(old_state.messages)
    new_state = State(messages=[response])
    return new_state

graph_builder.add_node("chatbot", chatbot_node)
```

### Line by line

| Code | Meaning |
|------|---------|
| `OPENAI_MODEL = os.getenv(...)` | Model name from `.env`; fallback `gpt-4o-mini` |
| `llm = ChatOpenAI(model=OPENAI_MODEL)` | Client at file load; API key from `OPENAI_API_KEY` via env |
| `old_state.messages` | Whatever Step 6 put in state — here one **user** dict (Gradio text) |
| `llm.invoke(...)` | Calls OpenAI; returns **`AIMessage`** (`response`) |
| `State(messages=[response])` | Return **update**: only the assistant message; `add_messages` keeps the user |
| `return new_state` | Same object as `return State(messages=[response])` |
| `add_node("chatbot", ...)` | Diagram name **`chatbot`** → this function |

**vs Project 1:** Project 1 ignored `old_state`. Here **`old_state.messages` is the prompt** to the model.

```text
  messages in:  [ user: "Explain LangGraph" ]
       │
       ▼  llm.invoke
  messages out: [ user: "...", assistant: AIMessage(...) ]  after merge
```

---

## Step 4 — Edges

```python
graph_builder.add_edge(START, "chatbot")
graph_builder.add_edge("chatbot", END)
```

Execution order is fixed: always **one** LLM call per `invoke`.

---

## Step 5 — Compile

```python
graph = graph_builder.compile()
```

After this, `graph.invoke(...)` is valid. Gradio is **not** open yet.

---

## Step 6 — `chat` (Gradio bridge — bottom of your file)

```python
def chat(user_input: str, history):
    initial_state = State(messages=[{"role": "user", "content": user_input}])
    result = graph.invoke(initial_state)
    print(result)
    return result['messages'][-1].content
```

| Part | Meaning |
|------|---------|
| `user_input` | Gradio 6 still passes the new message as the **first** argument (name can be `message` or `user_input`) |
| `history` | Prior UI turns — **your code does not use them**; each Send only sends **one** user line to the graph |
| `initial_state` | Backpack with a **single** user message |
| `graph.invoke` | Triggers **Step 7** |
| `print(result)` | Debug: full state after the run |
| `return ...content` | String Gradio shows as the assistant reply |

---

## Step 7 — Inside `graph.invoke` (not a separate function)

LangGraph:

1. `START` → **`chatbot`** node  
2. Runs **`chatbot_node(old_state)`** (Step 3)  
3. Merges messages with `add_messages`  
4. `END` → returns `result` dict to Step 6  

---

## Step 8 — Launch Gradio

```python
# Gradio 6: no type="messages" (removed — causes TypeError)
gr.ChatInterface(fn=chat).launch()
```

| Detail | Note |
|--------|------|
| `fn=chat` | Pass the **function**, not `chat()` |
| **Gradio 6** | Do **not** use `type="messages"` — it raises `TypeError` in `my-proj` (Gradio 6.18). |
| Runs at import | Lines **59–60** — runs when you execute the script |

---

## Project 1 vs Project 2 (quick)

| | PROJECT_1 | PROJECT_2 (your file) |
|---|-----------|------------------------|
| Node | `our_first_node` | `chatbot_node` |
| Uses `old_state.messages`? | No | **Yes** → OpenAI |
| Cost | Free | Tokens per Send |
| Gradio | `get_text`, `__main__` | Simpler `chat`, top-level `launch` |

---

## How to run

```bash
python GRADIO_GPT_CHAT_LANGGRAPH.py
```

Open the URL, chat, watch terminal `print(result)` if you want to inspect state.

---

## Troubleshooting

| Issue | Cause / fix |
|-------|-------------|
| `TypeError: ... 'type'` | Gradio 6 — use `gr.ChatInterface(fn=chat).launch()` |
| OpenAI auth error | `OPENAI_API_KEY` in `.env` |
| UI forgets old turns | `history` not passed into `State.messages` (by design in your `chat`) |
| Duplicate imports | Lines 3–4 and 8–9 — harmless, optional cleanup |

---

## What to try next

- Use `history` in `chat` like [`gradio_chatbot.py`](../../4_GRADIO/gradio_chatbot.py)  
- Add `system` message to `messages` before `invoke`  
- Second node after `chatbot` (chain in Step 4)

Course index: [`../../README.md`](../../README.md#topic-28-highlight).

---

## Line map (sync check with `.py`)

| Lines | Step | Content |
|-------|------|---------|
| 1–12 | — | Imports |
| 15 | — | `load_dotenv(override=True)` |
| 22–23 | **1** | `class State` |
| 27 | **2** | `graph_builder = StateGraph(State)` |
| 33–34 | **3** | `OPENAI_MODEL`, `llm = ChatOpenAI(...)` |
| 36–41 | **3** | `chatbot_node`, `add_node("chatbot", ...)` |
| 45–46 | **4** | `add_edge` × 2 |
| 50 | **5** | `graph = graph_builder.compile()` |
| 52–56 | **6** | `def chat` |
| 54 | **7** | `graph.invoke` (inside `chat`) |
| 59–60 | **8** | `gr.ChatInterface(fn=chat).launch()` |