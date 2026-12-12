# 25.2 – OpenTelemetry Fundamentals

**Chapter notes** for **Souvik’s** AI learning journey (`25_AI_Observability_and_LLMOps` · part **02** of **7**).

This is where we move from **understanding** observability concepts ([`1_what_is_ai_observability_and_llmops.md`](./1_what_is_ai_observability_and_llmops.md)) to **how we implement** them in a real Python application.

**OpenTelemetry (OTel)** is one of the most important technologies in modern observability — especially in cloud-native apps, microservices, Kubernetes, and **AI/LLM** workloads.

**This file:** theory only (concepts + plan). A small Python console exercise and Podman/Langfuse wiring come in later parts.

---

## Index

| # | Topic |
|---|--------|
| 1 | [What is OpenTelemetry?](#1-what-is-opentelemetry) |
| 2 | [What does OpenTelemetry collect?](#2-what-does-opentelemetry-collect) |
| 3 | [OpenTelemetry architecture](#3-opentelemetry-architecture) |
| 4 | [Understanding traces and spans](#4-understanding-traces-and-spans) |
| 5 | [Tracer — who creates spans?](#5-tracer--who-creates-spans) |
| 6 | [Context propagation](#6-context-propagation) |
| 7 | [Manual vs automatic instrumentation](#7-manual-vs-automatic-instrumentation) |
| 8 | [What is OTLP?](#8-what-is-otlp) |
| 9 | [OpenTelemetry in Python](#9-opentelemetry-in-python) |
| 10 | [Our practical implementation plan](#10-our-practical-implementation-plan) |
| 11 | [Key takeaways](#11-key-takeaways) |
| 12 | [Recommended official reading](#12-recommended-official-reading) |

---

## 1. What is OpenTelemetry?

**OpenTelemetry** is an open-source, **vendor-neutral** observability framework used to **generate, collect, and export** telemetry data from applications.

**In simple terms:**

Imagine your **Naive Multi-Folder RAG** application is running. You want to know:

- How long does embedding generation take?
- How long does document retrieval take?
- How long does the LLM API call take?
- Which operation failed?
- How long did the complete request take?

You **instrument** your Python application with OpenTelemetry to collect this information.

**Important idea:** instead of hand-writing ad-hoc `print` timers everywhere, OpenTelemetry provides **standard APIs and SDKs** to capture execution data in a consistent way — then send it to tools you choose (Langfuse, Jaeger, Prometheus, etc.).

**Layman:** OTel is the **universal plug** on your app that sends “what happened” data to monitoring tools, without locking you to one vendor.

---

## 2. What does OpenTelemetry collect?

OpenTelemetry supports three major **telemetry signals**:

| Signal | Purpose | RAG example |
| --- | --- | --- |
| **Traces** | Follow a request through operations | Complete RAG request |
| **Metrics** | Measure numerical performance over time | Request latency, token counters |
| **Logs** | Record application events | LLM API error, retrieval miss |

These are the same **three pillars** from **25.1**, now backed by an **instrumentation framework** instead of only conceptual description.

---

## 3. OpenTelemetry architecture

**OpenTelemetry is not a dashboard** or monitoring backend by itself.

It **collects and exports** telemetry. Other tools **store, search, and visualize** that data.

```text
Your Python RAG Application
  (application code + OpenTelemetry instrumentation)
              |
              v
      OpenTelemetry SDK
  (creates and processes telemetry)
              |
              v
        OTLP Exporter
  (sends telemetry to a receiver)
              |
              v
   Observability Backend
  (Langfuse / Jaeger / Prometheus — depends on signal)
              |
              v
 Visualization & analysis
  (dashboards, trace waterfall, alerts)
```

### Components

| Component | Meaning |
| --- | --- |
| **API** | Standard interfaces your application code calls |
| **SDK** | Implements telemetry creation, processing, and exporting |
| **Instrumentation** | Code (yours or libraries) that adds observability to operations |
| **Exporter** | Sends telemetry to another system (OTLP, console, etc.) |
| **Collector** | Optional middle tier — receives, processes, fans out telemetry |
| **Backend** | Stores and visualizes telemetry (not part of OTel itself) |

The **OpenTelemetry Collector** is optional; applications can also export **directly** to a compatible backend.

Official overview: [What is OpenTelemetry?](https://opentelemetry.io/docs/what-is-opentelemetry/)

---

## 4. Understanding traces and spans

This is probably the **most important** concept in OpenTelemetry.

| Term | Meaning |
|------|---------|
| **Trace** | The complete journey of **one** request |
| **Span** | **One** operation inside that request |

### Example: our RAG application

**Trace:** `RAG User Request` (root span — complete request)

| Span (child) | Operation | Time (illustrative) |
|--------------|-----------|---------------------|
| Child 1 | `query_embedding` | 200 ms |
| Child 2 | `folder_selection` | 50 ms |
| Child 3 | `document_retrieval` | 300 ms |
| Child 4 | `context_preparation` | 100 ms |
| Child 5 | `llm_generation` | 2,400 ms |
| **Total** | | **3,050 ms** |

```text
Trace: RAG User Request (root)
│
├── query_embedding          200 ms
├── folder_selection          50 ms
├── document_retrieval       300 ms
├── context_preparation      100 ms
└── llm_generation         2,400 ms
```

Each child span belongs to the **same trace** and has a **parent–child** relationship.

That becomes a **waterfall** view in a trace UI so you can see which step is slow.

More: [OpenTelemetry traces](https://opentelemetry.io/docs/concepts/signals/traces/)

### Important span terminology

| Term | Meaning |
| --- | --- |
| **Trace ID** | Unique identifier for a complete trace |
| **Span ID** | Identifier for an individual span |
| **Parent Span ID** | Links a child span to its parent |
| **Timestamp** | When an operation starts and ends |
| **Attributes** | Key–value metadata on a span (folder name, token count, …) |
| **Events** | Timestamped notes during a span (“retry”, “cache miss”) |
| **Status** | OK vs error for that operation |

**Example attributes** on a document-retrieval span (custom — you define them):

```text
operation: document_retrieval
folder: machine_learning
documents_found: 4
duration_ms: 300
status: OK
```

These are **illustrative** custom attributes, not automatic fields unless you or a library set them.

---

## 5. Tracer — who creates spans?

Before you write code, remember this triad:

| Piece | Role |
|-------|------|
| **TracerProvider** | Owns tracers and SDK configuration (sampling, exporters) |
| **Tracer** | Factory you use in app code: `tracer.start_as_current_span("name")` |
| **Span** | The object representing one operation while it runs |

**Layman:** the **Tracer** is the tool you hold in Python; each `with tracer.start_as_current_span(...)` opens a **span**; the **provider** wires where spans go when they finish.

You will set up **TracerProvider + exporter** once at startup, then create many spans per request.

---

## 6. Context propagation

Imagine your RAG application calls **other** services:

```text
Python RAG Application
        |
        v
Embedding Service
        |
        v
LLM API
```

How do we know all operations belong to the **same** original user request?

**Context propagation** carries trace identity across calls so spans **correlate** into one trace.

```text
Trace ID: ABC123

RAG Application          Span ID: 001
       |
       v
Embedding Service        Span ID: 002   Parent: 001
       |
       v
LLM Service              Span ID: 003   Parent: 001 (or 002, depending on nesting)
```

All operations share the **same Trace ID**.

This matters for **distributed systems** and microservices; it still helps in a **single-process** RAG script when you use threads or async tasks.

More: [Context propagation](https://opentelemetry.io/docs/concepts/context-propagation/)

---

## 7. Manual vs automatic instrumentation

OpenTelemetry supports two common approaches (often **combined**).

### Manual instrumentation

You explicitly create spans around important steps:

- Query embedding  
- Folder selection  
- Document retrieval  
- Context preparation  
- LLM generation  

**Pros:** full control, clear learning, RAG-specific attributes.  
**Cons:** more code to maintain.

### Automatic instrumentation

Libraries wrap supported frameworks (e.g. some HTTP clients, Flask, FastAPI) and create spans **without** you naming every call.

**Pros:** fast coverage for generic I/O.  
**Cons:** less RAG-specific detail unless you add manual spans too.

**For this chapter:** we start with **manual** instrumentation so you see exactly how each span is created; we can add auto-instrumentation for HTTP later.

More: [Instrumentation](https://opentelemetry.io/docs/concepts/instrumentation/)

---

## 8. What is OTLP?

**OTLP** = **OpenTelemetry Protocol** — the standard way to **transmit** telemetry between SDKs, collectors, and backends.

```text
OpenTelemetry SDK  →  generates telemetry
OTLP                 →  transports telemetry
Backend              →  receives and stores it
```

OTLP supports transports such as **gRPC** and **HTTP/protobuf**.

Docs: [OTLP specification](https://opentelemetry.io/docs/specs/otlp/)

---

## 9. OpenTelemetry in Python

Python packages you will use:

| Package | Purpose |
| --- | --- |
| `opentelemetry-api` | APIs for creating telemetry |
| `opentelemetry-sdk` | SDK implementation |
| `opentelemetry-exporter-otlp` | OTLP exporters |
| `opentelemetry-instrumentation` | Instrumentation helpers / auto-instrumentation |

**Install (when we code):** into your `my-proj` env, e.g. `pip install opentelemetry-api opentelemetry-sdk opentelemetry-exporter-otlp`.

**Note:** tracing and metrics are mature in Python; the **logs** bridge is still evolving — for this course we focus on **traces** first, then metrics, then logs ([part 25.5](./README.md)).

Official entry: [OpenTelemetry Python](https://opentelemetry.io/docs/languages/python/)

---

## 10. Our practical implementation plan

We apply these ideas to **Naive Multi-Folder RAG** (same pipeline as **25.1**):

| RAG operation | What we'll instrument |
| --- | --- |
| User query | **Root** trace / span |
| Query embedding | Child span |
| Folder selection | Child span |
| Document retrieval | Child span |
| Context preparation | Child span |
| LLM generation | Child span |

### First hands-on exercise (coming next)

A small Python program that:

1. Initializes OpenTelemetry (TracerProvider + exporter).  
2. Creates a **tracer**.  
3. Opens a **root** span (simulated RAG request).  
4. Opens **child** spans with realistic sleeps.  
5. Sets **attributes** (folder, doc count, status).  
6. Exports the trace to the **console** (then later OTLP → Langfuse).

After that works, we connect the same pattern to the real RAG app and to **Langfuse** (chapter parts **25.3+**).

**Baseline RAG code in this repo:** [`12_…/MULTI_DOCS_FULL_REAL_RAG_EXAMPLE/rag.py`](../12_RAG_Retrieval_Augmented_Generation/MULTI_DOCS_FULL_REAL_RAG_EXAMPLE/rag.py)

---

## 11. Key takeaways

- OpenTelemetry is an **open-source, vendor-neutral** observability framework.  
- It **generates, collects, and exports** telemetry — it is **not** the storage/UI layer.  
- Signals: **traces**, **metrics**, **logs** (same pillars as 25.1).  
- A **trace** = one request’s journey; a **span** = one operation.  
- **Context propagation** ties spans together across services and async work.  
- Instrumentation can be **manual**, **automatic**, or **both**.  
- **OTLP** carries telemetry to backends (Jaeger, Langfuse, Prometheus, …).  
- Before coding, be clear on: **Trace, Span, Tracer, SDK, Exporter** — then implementation is straightforward.

**Next topic:** [**25.3 – Langfuse Setup with Podman**](./3_langfuse_setup_with_podman.md) — self-host the UI, then create project API keys for **25.4**.

---

## 12. Recommended official reading

1. [What is OpenTelemetry?](https://opentelemetry.io/docs/what-is-opentelemetry/)  
2. [Traces concept](https://opentelemetry.io/docs/concepts/signals/traces/)  
3. [Context propagation](https://opentelemetry.io/docs/concepts/context-propagation/)  
4. [Instrumentation](https://opentelemetry.io/docs/concepts/instrumentation/)  
5. [Python getting started](https://opentelemetry.io/docs/languages/python/getting-started/)

**Previous:** [`1_what_is_ai_observability_and_llmops.md`](./1_what_is_ai_observability_and_llmops.md) (**25.1**)  
**Chapter index:** [`README.md`](./README.md)