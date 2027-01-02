# How LangChain, LangGraph, and LangSmith fit together (§70)

Chapter notes for **Souvik’s** AI learning journey (folder `29_LANGSMITH`).

**Previous:** [`1_introduction_to_langsmith.md`](./1_introduction_to_langsmith.md).

---

## Index

| # | Topic |
|---|--------|
| 1 | [Three roles in one sentence](#1-three-roles-in-one-sentence) |
| 2 | [Summary table](#2-summary-table) |
| 3 | [Product relationship (detailed)](#3-product-relationship-detailed) |
| 4 | [Execution picture](#4-execution-picture) |
| 5 | [What depends on what](#5-what-depends-on-what) |
| 6 | [Map to your repository chapters](#6-map-to-your-repository-chapters) |
| 7 | [When you only need one or two](#7-when-you-only-need-one-or-two) |

---

## 1. Three roles in one sentence

- **LangChain** → **Build** the app (models, prompts, tools, retrievers, parsers).  
- **LangGraph** → **Orchestrate** complex, **stateful**, multi-step or multi-agent **workflows** (graphs).  
- **LangSmith** → **Monitor, debug, and evaluate** what you built — in dev and production.

---

## 2. Summary table

| | **LangChain** | **LangGraph** | **LangSmith** |
|---|----------------|---------------|---------------|
| **Category** | Abstraction framework | Orchestration platform | Observability & eval platform |
| **Primary job** | Chain calls, memory helpers, tool integrations | Graph state, nodes, edges, persistence hooks | Traces, datasets, experiments, monitoring |
| **Analogy** | Toolbox | Workflow engine | Debugger & dashboard |
| **Requires the others?** | No | No (often uses LC components) | No (works with LC/LG best) |

---

## 3. Product relationship (detailed)

**LangChain** is an abstraction framework for building applications with large language models: chaining calls, connecting tools, retrieval, output parsing, and agent helpers.

**LangGraph** is a **separate** library/platform for **stable, explicit control flow** in agentic apps — graphs, checkpoints, interrupts, multi-agent patterns. It is **not** “just another import in LangChain,” though teams use them together.

**LangSmith** is a **monitoring and evaluation** product that integrates with **both** LangChain and LangGraph to give **visibility** (traces, latency, tokens) and **quality loops** (evals, comparisons, feedback).

Official positioning (paraphrased):

- LangChain → **components**  
- LangGraph → **orchestration** for resilient, repeatable workflows  
- LangSmith → **observe and improve** those workflows  

---

## 4. Execution picture

Conceptual stack (not every app uses all three):

```mermaid
flowchart TB
  subgraph build [Build time / code]
    LC[LangChain components\nLLM, tools, retriever, prompts]
    LG[LangGraph\nStateGraph, nodes, edges]
    LC --> LG
  end

  subgraph runtime [Runtime]
    APP[Your app\ninvoke / stream]
    LG --> APP
  end

  subgraph observe [Observe — optional but recommended for real apps]
    LS[LangSmith\ntraces, evals, projects]
    APP -.->|spans, runs| LS
    LC -.-> LS
    LG -.-> LS
  end

  USER[User] --> APP
  APP --> USER
```

Linear story for a **graph agent**:

```text
User message
    → Gradio / API
    → graph.invoke (LangGraph)
    → nodes call ChatOpenAI, tools, RAG (LangChain pieces inside nodes)
    → answer
    → (same run recorded in LangSmith as a trace)
```

---

## 5. What depends on what

| Statement | True? |
|-----------|--------|
| LangGraph **requires** LangChain | **No** — but LangChain chat models/tools are common inside nodes |
| LangSmith **requires** LangGraph | **No** — trace plain Python, LangChain chains, or other frameworks |
| LangChain **requires** LangSmith | **No** — Smith is optional for development and production visibility |
| All three from same ecosystem | **Yes** — designed to work together |

**LangSmith** can also observe apps that use **only** OpenAI SDK or **only** LangGraph — configuration and auto-instrumentation vary; check current docs for your stack.

---

## 6. Map to your repository chapters

| LangSmith concept | Your earlier chapter |
|-------------------|----------------------|
| Traces, latency, tokens | [`25_AI_Observability_and_LLMOps`](../25_AI_Observability_and_LLMOps/) |
| LangChain building blocks | [`13_LANGCHAIN`](../13_LANGCHAIN/) |
| LangGraph vs LangChain | [`4_langchain_vs_langgraph.md`](../13_LANGCHAIN/4_langchain_vs_langgraph.md) |
| Graph labs | [`28_LANGGRAPH`](../28_LANGGRAPH/) |
| RAG to debug/evaluate | [`12_RAG`](../12_RAG_Retrieval_Augmented_Generation/) · [`22_` FAISS/re-rank](../22_ADVANCED_RAG_HYBRID_SEARCH_RE-RANK_FAISS/) |
| Agent / tool ideas | [`18_AI_AGENTS_INTRO`](../18_AI_AGENTS_INTRO/) · [`20_MCP_AGENT_LOOP`](../20_MCP_AGENT_LOOP/) |

Planned glue script in this folder: [`LANGCHAIN_LANGGRAPH_LANGSMITH.py`](./LANGCHAIN_LANGGRAPH_LANGSMITH.py) (LangGraph + search tool) — document and harden in a later project note; enable `LANGSMITH_TRACING` when you run it.

---

## 7. When you only need one or two

| You are building… | Typical stack |
|-------------------|---------------|
| Simple script + OpenAI | OpenAI SDK only; optional LangSmith tracing |
| Fixed RAG pipeline | LangChain or your own RAG (`12`/`22`); Langfuse **or** LangSmith for traces |
| Agent with branches/loops | LangGraph (`28`); LangSmith to debug each node |
| MCP agent loop | Topic `20` — observability from Topic `25` or LangSmith if you add LC/LG |

**Takeaway:** Learn **LangGraph** to control flow; add **LangSmith** (or keep **Langfuse** from Ch 25) when you need to **see** and **score** runs at scale.

Chapter index: [`README.md`](./README.md) · Main course table: [`../README.md`](../README.md#topic-29-highlight).