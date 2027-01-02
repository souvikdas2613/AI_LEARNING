# Introduction to LangSmith (§69.1)

Chapter notes for **Souvik’s** AI learning journey (folder `29_LANGSMITH`).

**LangSmith** is a **developer platform** (from the makers of **LangChain**) for **testing, monitoring, and evaluating** LLM applications.

| Focus | Meaning |
|-------|---------|
| **Observability** | See what happened inside each request |
| **Debugging** | Find which step broke or slowed down |
| **Evaluation** | Measure quality, compare prompts/models, catch regressions |

**Next note:** [`2_langchain_langgraph_and_langsmith_together.md`](./2_langchain_langgraph_and_langsmith_together.md) — LangChain + LangGraph + LangSmith (§70).

**Related (general LLMOps):** [`1_what_is_ai_observability_and_llmops.md`](../25_AI_Observability_and_LLMOps/1_what_is_ai_observability_and_llmops.md) — pillars, RAG latency story, **Langfuse** lab.

---

## Index

| # | Topic |
|---|--------|
| 1 | [Analogy — toolbox, engine, dashboard](#1-analogy--toolbox-engine-dashboard) |
| 2 | [What LangSmith does](#2-what-langsmith-does) |
| 3 | [Why you need it — broken RAG answer](#3-why-you-need-it--broken-rag-answer) |
| 4 | [Tracing — core idea](#4-tracing--core-idea) |
| 5 | [Core product areas](#5-core-product-areas) |
| 6 | [Evaluation basics (especially RAG)](#6-evaluation-basics-especially-rag) |
| 7 | [LangSmith vs Langfuse vs OpenTelemetry](#7-langsmith-vs-langfuse-vs-opentelemetry) |
| 8 | [Minimal Python setup (tracing)](#8-minimal-python-setup-tracing) |
| 9 | [Suggested learning order in this repo](#9-suggested-learning-order-in-this-repo) |
| 10 | [More — platform & when to use it](#10-more--platform--when-to-use-it) |

---

## 1. Analogy — toolbox, engine, dashboard

| Product | Role | One line |
|---------|------|----------|
| **LangChain** | Toolbox | Models, prompts, tools, retrievers — **build** the app |
| **LangGraph** | Workflow engine | State, nodes, edges — **orchestrate** agents |
| **LangSmith** | Debugger & dashboard | Traces, evals, experiments — **watch and improve** |

LangSmith does **not** replace LangChain or LangGraph. It **observes** apps built with them (and can trace many Python/LLM stacks with instrumentation).

---

## 2. What LangSmith does

- **Logs** LLM calls, chains, agent/graph steps, tool calls (when instrumented).
- **Traces** the path **input → intermediate steps → output** with timing and errors.
- **Evaluates** responses (automated metrics, LLM-as-judge, human feedback).
- **Compares** experiments (prompt v2 vs v1, model A vs B).
- **Supports** prompt iteration and regression checks before/after deploy.

---

## 3. Why you need it — broken RAG answer

User asks: *“What is energy-efficient RAG?”*

Your stack might run:

1. Embed query  
2. FAISS retrieve  
3. Cross-encoder re-rank  
4. LLM generate  

The answer is **wrong**. Without traces you only see “bad output.” With LangSmith-style tracing you can ask:

| Question | Example finding |
|----------|-----------------|
| Retrieval weak? | Irrelevant chunks in trace |
| Re-rank wrong? | Good doc dropped in step 4 |
| Context wrong? | Prompt shows empty context |
| Model fault? | Good context, hallucinated answer |
| Cost/latency? | Token counts and ms per step |

That matches the motivation you already studied in **Topic 25** — LangSmith is one **product** that implements those ideas for LangChain/LangGraph-heavy apps.

```mermaid
flowchart LR
  Q[User query] --> E[Embed]
  E --> F[FAISS]
  F --> R[Re-rank]
  R --> L[LLM]
  L --> A[Answer]
```

Each box can appear as a **span** in a trace with inputs, outputs, and duration.

---

## 4. Tracing — core idea

A **trace** is one end-to-end run (one user request or one `graph.invoke`).

| Term | Meaning |
|------|---------|
| **Trace** | Full execution record for one request |
| **Run** | One operation inside a trace (e.g. one LLM call) |
| **Span** | Timed unit of work (nested under a trace) |
| **Thread** | Related runs in a **conversation** (multi-turn debugging) |

LangChain/LangGraph integrations often **auto-emit** traces when env vars are set (see below). You can also wrap functions with `@traceable`.

---

## 5. Core product areas

| Area | Purpose |
|------|---------|
| **Tracing** | Inspect prompts, tool calls, retrieval, latency |
| **Evaluation** | Score faithfulness, relevance, custom rubrics |
| **Datasets & experiments** | Fixed Q&A sets; run app versions side by side |
| **Human feedback** | Label bad answers; improve prompts/data |
| **Monitoring** | Production traffic, errors, usage over time |

---

## 6. Evaluation basics (especially RAG)

For RAG-style apps, four metrics names appear often:

| Metric | What it asks |
|--------|----------------|
| **Context precision** | Are retrieved docs relevant? |
| **Context recall** | Did we retrieve the needed facts? |
| **Faithfulness** | Is the answer **supported** by retrieved context? |
| **Answer relevance** | Does the answer address the question? |

Example:

- **Question:** What is FAISS?  
- **Context:** FAISS is a library for efficient similarity search.  
- **Answer:** FAISS is a vector similarity search library.  

Faithfulness should score well. Automated judges help at scale; they are not perfect ground truth.

Topic **25** + **22** (re-rank/FAISS) give you the app to evaluate; LangSmith gives a **hosted** place to run and compare evals (Langfuse is the self-host path you already documented).

---

## 7. LangSmith vs Langfuse vs OpenTelemetry

You already touched this in Topic **25**. Short comparison:

| Capability | LangSmith | Langfuse (your Ch 25) | OpenTelemetry |
|------------|-----------|------------------------|---------------|
| LLM tracing | Yes | Yes | With instrumentation |
| Token / cost visibility | Yes | Yes | With instrumentation |
| Built-in eval / datasets | Strong | Yes | No (bring your own) |
| Human feedback UI | Yes | Yes | No |
| Open source | No (hosted product) | Yes (core) | Yes (standard) |
| Typical use | LangChain/LangGraph teams | Self-host, OTel export | Universal telemetry |

**OpenTelemetry** = standard + exporters. **LangSmith / Langfuse** = **AI-native** UIs and eval workflows on top of similar trace data.

Do **not** re-learn generic observability here — read [`25_AI_Observability_and_LLMOps/README.md`](../25_AI_Observability_and_LLMOps/README.md) first; use **29** for LangSmith’s role in the **LangChain trio**.

---

## 8. Minimal Python setup (tracing)

```bash
pip install -U langsmith
```

Create a project at [smith.langchain.com](https://smith.langchain.com) and add to [`.env`](../) (or export):

```bash
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your-key-here
LANGSMITH_PROJECT=ai-learning-29-langsmith
```

With **LangChain/LangGraph**, many calls trace automatically when `LANGSMITH_TRACING=true`. Minimal manual example:

```python
from langsmith import traceable

@traceable
def retrieve_documents(question: str):
    return ["FAISS is a similarity search library", "RAG combines retrieval with generation"]

@traceable
def generate_answer(question: str):
    docs = retrieve_documents(question)
    return {"question": question, "context": docs, "answer": "RAG grounds the LLM on retrieved text."}
```

Run once, open the project in the LangSmith UI, inspect the trace tree.

**How to run:** `python your_script.py` (after `pip install langsmith`).

---

## 9. Suggested learning order in this repo

```text
25  Observability fundamentals + Langfuse (Podman)
28  LangGraph (graphs you want to observe)
29  LangSmith (this chapter) — trace/eval those graphs
12 / 22  RAG to evaluate (faithfulness, retrieval)
```

Later: add a small **PROJECT** under `29_LANGSMITH/` that enables tracing on a copy of [`28_LANGGRAPH/PROJECT_2`](../28_LANGGRAPH/PROJECT_2_TEST_LANGGRAPH/) graph.

---

## 10. More — platform & when to use it

Optional vs mandatory, agentic RAG loop debugging, scenario table (“do I need LangSmith?”), pricing pointer, minimal learning path:

→ [`3_why_the_langsmith_platform_and_when_to_use_it.md`](./3_why_the_langsmith_platform_and_when_to_use_it.md)

Official overview: [langsmith.com](https://langsmith.com).

Chapter index: [`README.md`](./README.md).