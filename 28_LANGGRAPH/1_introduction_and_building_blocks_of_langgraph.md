# Introduction and building blocks of LangGraph

Chapter notes for **Souvik’s** AI learning journey (folder `28_LANGGRAPH`).

**LangGraph** is a framework for building **production-ready** LLM applications by giving you explicit **control over execution flow**. It was developed by the LangChain team to manage **control flow** in apps that integrate a large language model.

**LangChain** provides a standard interface to models and other components — retrieval, LLM calls, tool calls, prompts, and more. Classes from LangChain **may** appear inside LangGraph graphs, but they are **not required**. The two packages are separate and can be used in isolation; in practice, most tutorials and repos use them **together**.

Compare packages and mental models in depth: [`4_langchain_vs_langgraph.md`](../13_LANGCHAIN/4_langchain_vs_langgraph.md).  
Earlier agent context: [`agents_and_tools.md`](../6_AGENTS_AND_TOOLS/agents_and_tools.md).

---

## Index

| # | Topic |
|---|--------|
| 1 | [Why LangGraph — control on the spectrum](#1-why-langgraph--control-on-the-spectrum) |
| 2 | [Components of LangGraph](#2-components-of-langgraph) |
| 3 | [How LangGraph works](#3-how-langgraph-works) |
| 4 | [LangGraph and LangChain packages](#4-langgraph-and-langchain-packages) |
| 5 | [Building blocks](#5-building-blocks-of-langgraph) |
| 6 | [Minimal graph example](#6-minimal-graph-example) |
| 7 | [LangGraph vs plain Python](#7-langgraph-vs-plain-python) |

---

## 1. Why LangGraph — control on the spectrum

**Code agents** (for example in [smolagents](https://github.com/huggingface/smolagents)) are very **free**: they can call multiple tools in one step, invent tools, and improvise. That flexibility can make behavior **less predictable** and **harder to control** than agents that stick to a structured tool schema (for example JSON tool calls).

**LangGraph** sits on the **other end of that spectrum**. It shines when you need **control** over how an agent runs:

- Fixed or **conditional** step order  
- **Branching** and **loops** you can draw and reason about  
- **Shared state** passed between steps  
- **Tracing**, checkpoints, and **human-in-the-loop** (platform / Studio features)

Put simply: if your application is a **series of steps** that must be orchestrated in a specific way, with **decisions at junction points**, LangGraph gives you the structure to do that while still using LLMs where they help.

---

## 2. Components of LangGraph

LangGraph is usually described as three layers:

| Component | Role |
|-----------|------|
| **LangGraph framework** | Python (and JS) library: `StateGraph`, nodes, edges, compile, invoke — what you code in this chapter folder. |
| **LangGraph Studio** | Visual IDE to inspect graphs, run flows, and debug state (local or connected to your app). |
| **LangGraph Platform** | Hosted deployment, persistence, scaling, and ops features for production graphs (optional; not required to learn the building blocks). |

For learning, start with the **framework** (State, nodes, edges, `compile`). Add Studio when you want visualization and debugging; consider **Platform** when you need managed deployment and durable runs.

---

## 3. How LangGraph works

At its core, LangGraph uses a **directed graph** to define application flow.

### Nodes

**Nodes** are points on the graph — each is typically a **Python function** that implements one piece of logic or one operation.

- Input: the **current state**  
- Action: may call an LLM, call a tool, branch on logic, ask a human, etc.  
- Output: **updates** to state (see immutability below)

Treat state as **immutable** in spirit: the node should **not** silently mutate a shared object in place; it **returns** a new state (or a partial update that the runtime merges).

### Edges

**Edges** connect nodes and define **what runs next**.

| Edge type | Behavior |
|-----------|----------|
| **Normal edge** | Unconditionally go to the next node (for example `node_2` → `END`). |
| **Conditional edge** | A Python **routing function** reads state and returns the **name** of the next node (or a list for parallel fan-out in advanced graphs). |

So edges are not only “lines on a diagram” — conditional edges are **functions** that implement `if this state, go there`.

### State

**State** is **user-defined** and **maintained by the runtime** as execution moves through the graph.

- It is the **single shared snapshot** of your application (messages, flags, tool results, custom fields).  
- Routing functions and nodes **read** it to decide what to do next.  
- It is **data** (often a `TypedDict` or similar), **not** a function.

When choosing the next node, you look at **current state**.

---

## 4. LangGraph and LangChain packages

| | **LangChain** (`langchain`, `langchain-core`, integrations) | **LangGraph** (`langgraph`) |
|---|--------------------------------------------------------------|-----------------------------|
| **Primary job** | Components: models, prompts, tools, retrievers, parsers | **Orchestration**: graph, state, edges, persistence hooks |
| **Control flow** | Chains and agents — often **linear** or framework-managed loops | **Explicit graph**: you name nodes and transitions |
| **Required coupling** | None — import only what you need | None — you can call raw APIs inside nodes |
| **Typical combo** | `ChatOpenAI`, `tool`, RAG retriever **inside** node functions | `StateGraph` wires those calls into a workflow |

Install for local experiments (use your `my-proj` env):

```bash
pip install langgraph langchain-core
```

Add integration packages as needed (for example `langchain-openai`).

Deeper comparison table and agent-loop diagram: [`4_langchain_vs_langgraph.md`](../13_LANGCHAIN/4_langchain_vs_langgraph.md).

---

## 5. Building blocks of LangGraph

Four ideas cover most graphs you will build:

1. **State** — schema for everything that flows through the app  
2. **Nodes** — functions that read state and return updates  
3. **Edges** — fixed or conditional paths between nodes  
4. **StateGraph** — builder you `compile()` into a runnable graph  

### 5.1 State

State is the central concept. Define it with a typed structure (here `TypedDict`):

```python
from typing_extensions import TypedDict


class State(TypedDict):
    graph_state: str
```

You can add message lists, counters, tool outputs, or any fields your workflow needs.

### 5.2 Nodes

Each node:

- Takes **state** as input  
- Performs work  
- Returns **partial updates** (keys merged into state)

```python
def node_1(state):
    print("---Node 1---")
    return {"graph_state": state["graph_state"] + " I am"}


def node_2(state):
    print("---Node 2---")
    return {"graph_state": state["graph_state"] + " happy!"}


def node_3(state):
    print("---Node 3---")
    return {"graph_state": state["graph_state"] + " sad!"}
```

Nodes often contain:

- **LLM calls** — generate text or structured decisions  
- **Tool calls** — APIs, databases, files  
- **Conditional logic** — prepare routing hints in state  
- **Human intervention** — pause for approval or input (with checkpointers / Studio)

### 5.3 Edges

**Conditional routing** after `node_1` — return the **next node name**:

```python
import random
from typing import Literal


def decide_mood(state) -> Literal["node_2", "node_3"]:
    # In real graphs, use state (user intent, LLM output, errors, etc.)
    # Demo: random branch
    if random.random() < 0.5:
        return "node_2"
    return "node_3"
```

Fixed edges are declared on the builder (`add_edge`); conditional ones use `add_conditional_edges` with a function like `decide_mood`.

### 5.4 StateGraph

The **StateGraph** holds the workflow definition:

```python
from langgraph.graph import END, START, StateGraph

builder = StateGraph(State)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)
builder.add_node("node_3", node_3)

builder.add_edge(START, "node_1")
builder.add_conditional_edges("node_1", decide_mood)
builder.add_edge("node_2", END)
builder.add_edge("node_3", END)

graph = builder.compile()
```

- **`START`** — entry; **`END`** — terminal  
- **`compile()`** — produces an invokable graph (optionally with checkpointer, interrupts, etc. later)

---

## 6. Minimal graph example

**Invoke** the compiled graph:

```python
result = graph.invoke({"graph_state": "Hi, I am Alex and"})
print(result["graph_state"])
```

**Visualize** (Jupyter or any environment with graph rendering support):

```python
from IPython.display import Image, display

display(Image(graph.get_graph().draw_mermaid_png()))
```

That PNG is a **Mermaid** rendering of nodes and edges — useful when explaining flows to teammates.

### How to run

Save the state, nodes, router, and builder in one file (for example `mood_graph.py`), add at the bottom:

```python
if __name__ == "__main__":
    out = graph.invoke({"graph_state": "Hi, I am Alex and"})
    print(out["graph_state"])
```

```bash
python mood_graph.py
```

---

## 7. LangGraph vs plain Python

You might ask: *“Couldn’t I write regular Python with `if` / `else` for all of this?”*

**Yes** — for small scripts, plain code is fine. LangGraph pays off when complexity grows:

| Concern | Plain Python | LangGraph |
|---------|--------------|-----------|
| Branching / loops | Nested `if` and manual state dict | First-class **graph** and **conditional edges** |
| Visibility | Read code paths | **Diagram** + Studio |
| Debugging long runs | Print statements | **Traces**, thread IDs, checkpoints |
| Human approval | Custom glue | **Interrupts** / resume patterns |
| Multi-agent | Ad-hoc wiring | Subgraphs and shared state patterns |

You can build the same app without LangGraph; the framework gives you **shared abstractions** so orchestration stays consistent as the workflow grows.

---

## Quick reference

```text
State  = typed data flowing through the app
Node   = fn(state) → partial state update
Edge   = fixed next step OR router(state) → next node name
Graph  = StateGraph → add_node / add_edge / add_conditional_edges → compile() → invoke()
```

**Hands-on:** [`PROJECT_1_TEST_LANGGRAPH/test_langgraph_graph.md`](./PROJECT_1_TEST_LANGGRAPH/test_langgraph_graph.md) — `State` + `add_messages`, one node, `graph.invoke`, Gradio chat (`python TEST_LANGGRAPH_GRAPH.py`).

**Observe & evaluate graphs:** [`29_LANGSMITH/`](../29_LANGSMITH/) — LangSmith tracing/eval (after Topic **25** observability basics).

**Next steps in this module:** LLM nodes, tools, memory/checkpointing, and multi-agent patterns in follow-on notes and projects under `28_LANGGRAPH`.