# Why the LangSmith platform — and when you need it

Chapter notes for **Souvik’s** AI learning journey (folder `29_LANGSMITH`).

**Official site:** [langsmith.com](https://langsmith.com) — product overview, plans, and docs entry.  
**Developer UI:** [smith.langchain.com](https://smith.langchain.com) — sign in, API keys, trace projects.

**Context chat:** [Why LangSmith if you already have LangGraph?](https://chatgpt.com/s/t_6b38fdf8ca3481918bbe136c6c6d1514) (shared outline used for this note).

**Previous:** [`1_introduction_to_langsmith.md`](./1_introduction_to_langsmith.md) · [`2_langchain_langgraph_and_langsmith_together.md`](./2_langchain_langgraph_and_langsmith_together.md)

---

## Index

| # | Topic |
|---|--------|
| 1 | [LangSmith is optional — but valuable](#1-langsmith-is-optional--but-valuable) |
| 2 | [What the website / UI gives you](#2-what-the-website--ui-gives-you) |
| 3 | [Agentic RAG graph — where LangSmith helps](#3-agentic-rag-graph--where-langsmith-helps) |
| 4 | [Do you really need it?](#4-do-you-really-need-it) |
| 5 | [Platform pieces (from langsmith.com)](#5-platform-pieces-from-langsmithcom) |
| 6 | [Pricing — verify on the site](#6-pricing--verify-on-the-site) |
| 7 | [LangSmith vs your Langfuse chapter](#7-langsmith-vs-your-langfuse-chapter) |
| 8 | [What to learn in this repo (minimal)](#8-what-to-learn-in-this-repo-minimal) |

---

## 1. LangSmith is optional — but valuable

| Statement | Meaning |
|-----------|---------|
| **Not required** to **build** or **run** LangGraph | Your graph runs with `compile()` + `invoke()` and a normal API key |
| **Additional engineering tool** | A **visual** place to understand, debug, test, and monitor runs |
| **Framework-agnostic** (positioning) | [LangSmith](https://langsmith.com) markets itself beyond only LangChain — but LC/LG integrations are the smoothest path in this course |

Without LangSmith you debug with `print`, logs, and local tools (like **Langfuse** in Topic **25**). With LangSmith you open a **trace tree** in the browser.

---

## 2. What the website / UI gives you

For **each execution**, you can inspect:

| What you want to know | What LangSmith shows |
|------------------------|----------------------|
| What did the LLM receive? | Input prompts / message lists |
| What did FAISS (or retriever) return? | Retrieved documents in the span |
| What did the model output? | Completion text, tool calls |
| Why did it fail? | Error traces per step |
| Which step was slow? | Latency per run/span |
| Token / cost | Usage on LLM spans |
| Is the answer good? | Evaluation scores, experiments |

That replaces a wall of unstructured `print(result)` output — especially when a graph has **many nodes** and **loops**.

---

## 3. Agentic RAG graph — where LangSmith helps

Future **§28** agentic RAG (grader + rewrite loop) is hard to debug by reading code alone:

```text
User Query
     |
     v
Query Analyzer
     |
     v
FAISS Retriever
     |
     v
Document Grader
     |
     +---- Relevant? ----+
     |                   |
    Yes                  No
     |                   |
     v                   v
  LLM Answer       Rewrite Query
     |                   |
     v                   |
    END <----------------+
```

```mermaid
flowchart TB
  Q[User query] --> A[Query analyzer]
  A --> F[FAISS retriever]
  F --> G[Document grader]
  G -->|relevant| L[LLM answer]
  G -->|not relevant| R[Rewrite query]
  L --> E[END]
  R --> F
```

When answers are **sometimes wrong**, LangSmith helps you see whether:

- retrieval returned junk,
- the grader routed wrong,
- the rewrite loop never converged,
- or the LLM ignored good context.

Tie-in chapters: [`22_ADVANCED_RAG_HYBRID_SEARCH_RE-RANK_FAISS`](../22_ADVANCED_RAG_HYBRID_SEARCH_RE-RANK_FAISS/) (FAISS, re-rank) · [`28_LANGGRAPH`](../28_LANGGRAPH/) (graph control flow).

---

## 4. Do you really need it?

Practical guidance (from course discussion — use your own judgment in production):

| Scenario | LangSmith |
|----------|-----------|
| Basic Python / Gradio chatbot | Usually **not necessary** |
| Simple one-shot RAG | **Optional** |
| Complex **agentic** RAG (loops, graders) | **Very useful** |
| Multi-agent graphs | **Highly useful** |
| Production LLM app | **Strongly recommended** (some observability stack — Smith, Langfuse, or OTel + tooling) |

For **PROJECT_1 / PROJECT_2** in Topic 28, LangSmith is **learning optional**; for a **looping agentic RAG** capstone, it becomes **worth the setup**.

---

## 5. Platform pieces (from langsmith.com)

[LangSmith](https://langsmith.com) describes an **agent engineering** lifecycle — you do not need every product on day one:

| Pillar (marketing name) | Layman purpose |
|-------------------------|----------------|
| **Observability** | Traces, dashboards, debug failures, cost/latency |
| **Evaluation** | Datasets, LLM-as-judge, compare prompt/model versions |
| **Agent Server** (deploy) | Hosted/durable agent runtime — enterprise-oriented |
| **Engine** | Cluster production issues, suggest fixes (newer platform tier) |
| **Fleet** | No-code agents for non-dev teams |

**Your course focus:** **Observability + one evaluation experiment** — enough to understand why the platform exists. Deploy/Engine/Fleet are “know they exist,” not required for chapter 29 labs.

---

## 6. Pricing — verify on the site

Plans and limits **change**. Always check [langsmith.com](https://langsmith.com) or the in-app billing page before you rely on quotas.

As of common **Developer** positioning (shared learning notes, **not** a guarantee):

| Plan | Typical positioning |
|------|---------------------|
| **Developer** | Free tier for individuals; limited traces/month then pay-as-you-go |
| **Plus** | Paid seat for teams |
| **Enterprise** | Custom |

Sign up at [smith.langchain.com](https://smith.langchain.com), create an API key, set `LANGSMITH_API_KEY` in [`.env`](../) — see [`1_introduction_to_langsmith.md`](./1_introduction_to_langsmith.md) §8.

---

## 7. LangSmith vs your Langfuse chapter

| | **Topic 25 — Langfuse** | **Topic 29 — LangSmith** |
|---|-------------------------|---------------------------|
| **Goal** | AI observability concepts + **self-host** (Podman) | **LangChain ecosystem** hosted debugger/eval UI |
| **Overlap** | Traces, tokens, evals, human feedback | Same problem space |
| **Pick one to start** | Already built RAG + Langfuse path | Natural if you live in LC/LG daily |

You do **not** need both for learning. **LangSmith is not mandatory** if you are comfortable with Langfuse + OpenTelemetry from Topic **25**.

---

## 8. What to learn in this repo (minimal)

Do **not** try to master the entire LangSmith platform in one sitting.

```text
28_LANGGRAPH   → one working graph (you have PROJECT_1 / PROJECT_2)
       ↓
29_LANGSMITH   → LANGSMITH_TRACING=true on that graph
       ↓
       → open ONE trace in the UI; read every span
       ↓
       → ONE small evaluation experiment (optional next project)
```

Architecture story for a future capstone:

| Layer | Your repo |
|-------|-----------|
| **LangGraph** | Agent workflow (nodes, conditional edges, loops) |
| **FAISS + LLM** | Retrieval + generation ([`22_`](../22_ADVANCED_RAG_HYBRID_SEARCH_RE-RANK_FAISS/)) |
| **LangSmith** | Trace, debug, evaluate |

Script to grow into that story: [`LANGCHAIN_LANGGRAPH_LANGSMITH.py`](./LANGCHAIN_LANGGRAPH_LANGSMITH.py) (tools + graph — document when stable).

Chapter index: [`README.md`](./README.md).