# What is AI Observability and LLMOps?

**Chapter notes** for **Souvik’s** AI learning journey (folder `25_AI_Observability_and_LLMOps`).

**LLMOps** is how you **ship and run** LLM apps like real software: deploy, **observe**, evaluate, and improve — not only a one-off demo on your laptop. **AI observability** is the “eyes open” part: logs, metrics, and traces so you can debug latency, cost, errors, and answer quality.

**Part 25.1** below is theory only (no Podman or instrumentation code yet). Chapter roadmap: [`README.md`](./README.md)

---

## Index

| # | Topic |
|---|--------|
| 1 | [What is AI Observability?](#1-what-is-ai-observability) |
| 2 | [Why Do We Need AI Observability?](#2-why-do-we-need-ai-observability) |
| 3 | [Three Pillars of Observability](#3-three-pillars-of-observability) |
| 4 | [Traditional Observability vs AI Observability](#4-traditional-observability-vs-ai-observability) |
| 5 | [Important AI Observability Parameters](#5-important-ai-observability-parameters) |
| 6 | [Applying Observability to Our Multi-Folder RAG Project](#6-applying-observability-to-our-multi-folder-rag-project) |
| 7 | [Popular Tools Used in AI Observability](#7-popular-tools-used-in-ai-observability) |
| 8 | [Key Takeaways](#8-key-takeaways) |

---

# 25.1 – AI Observability Fundamentals

## 1. What is AI Observability?

AI Observability is the ability to understand, monitor, and analyze the internal behaviour and performance of an AI application by collecting and examining its execution data.

It helps us understand:

- What happened during an AI request?
- How long did each operation take?
- Where did the application spend most of its time?
- How many tokens did the LLM consume?
- Why did an AI request fail?
- Was the generated answer relevant and accurate?
- How much did each request cost?

**In simple terms:**

AI Observability helps us understand what is happening inside our AI application, identify problems, and improve its performance, reliability, and quality.

---

## 2. Why Do We Need AI Observability?

Consider a simple RAG application.

A user submits a question, and the application retrieves relevant documents and sends the context to an LLM to generate an answer.

Suppose the application takes 10 seconds to respond.

Without observability, we only know that the response took 10 seconds.

But we don't know:

- Whether document retrieval was slow.
- Whether embedding generation took too long.
- Whether the LLM API was slow.
- Whether too many tokens were sent to the LLM.
- Whether an API error or retry occurred.

AI Observability helps us identify exactly where the problem occurred.

### Key benefits

1. **Performance Monitoring:** Identify slow operations and improve response times.
2. **Cost Optimization:** Monitor token consumption and LLM API costs.
3. **Error Detection:** Identify API failures, timeouts, and application exceptions.
4. **Quality Monitoring:** Evaluate the relevance and accuracy of AI-generated answers.
5. **Reliability:** Understand application behaviour and troubleshoot failures.
6. **Optimization:** Identify opportunities to improve the overall AI pipeline.

---

## 3. Three Pillars of Observability

Observability is commonly built around three fundamental pillars:

### 3.1 Logs – What happened?

Logs are records of events that occur during application execution.

They help developers understand what happened at a particular point in time.

**Example:**

```text
INFO: User query received.
INFO: Selected folder: Machine Learning.
INFO: Document retrieval completed.
INFO: Sending context to LLM.
ERROR: LLM API request timed out.
```

Logs provide detailed information about individual application events.

### 3.2 Metrics – How much or how often?

Metrics are numerical measurements collected over time.

They help us understand application performance and identify trends.

**Examples:**

| Metric | Example |
|---|---:|
| Total requests | 1,000 |
| Average response latency | 2.5 seconds |
| Average input tokens | 1,200 |
| Average output tokens | 350 |
| Failed requests | 15 |
| Error rate | 1.5% |

Metrics are useful for dashboards, performance monitoring, and alerting.

### 3.3 Traces – Where did the time go?

A trace represents the journey of a request through an application.

It contains individual operations called **spans**.

Each span represents an operation, such as embedding generation, document retrieval, or an LLM API call.

**Example: Naive Multi-Folder RAG execution**

```text
User Query
    |
    |-- Generate Query Embedding
    |
    |-- Select Relevant Folder
    |
    |-- Search Relevant Documents
    |
    |-- Prepare Context
    |
    |-- Call LLM API
    |
    |-- Generate Final Answer
```

A trace helps us understand how much time each operation consumed.

**Example timings (illustrative):**

| Operation | Execution Time |
|---|---:|
| Query embedding | 200 ms |
| Document retrieval | 300 ms |
| Context preparation | 100 ms |
| LLM generation | 2,400 ms |
| Total | 3,000 ms |

Here, LLM generation accounts for most of the execution time.

This helps us identify where optimization efforts should be focused.

---

## 4. Traditional Observability vs AI Observability

Traditional application monitoring focuses primarily on infrastructure and application behaviour.

AI applications introduce additional areas that need monitoring.

| Traditional Application | AI Application |
|---|---|
| CPU utilization | Token consumption |
| Memory utilization | LLM resource usage |
| HTTP request latency | LLM response latency |
| HTTP errors | LLM API failures |
| Database query latency | Embedding and retrieval latency |
| Service availability | AI pipeline reliability |
| Application logs | LLM prompts, responses and execution events |
| Application performance | AI response quality |

AI observability extends traditional application observability to cover model interactions, retrieval behaviour, token usage, and AI-generated output quality.

---

## 5. Important AI Observability Parameters

When monitoring an AI application, we should pay attention to the following parameters.

| Parameter | Description |
|---|---|
| Latency | Time taken to complete a request |
| Token Usage | Number of input and output tokens consumed |
| Cost | Estimated or actual LLM API cost |
| Error Rate | Percentage of failed requests |
| Throughput | Number of requests processed over time |
| Retrieval Performance | Time taken to retrieve relevant documents |
| Response Quality | Relevance, correctness and usefulness of generated answers |
| Model Information | Model name and version used for inference |

These parameters help us understand both technical performance and the quality of the AI application.

---

## 6. Applying Observability to Our Multi-Folder RAG Project

We will use our existing Naive Multi-Folder RAG application as the practical reference throughout this chapter.

Our application follows this execution flow:

```text
User Query
    |
    v
Query Embedding
    |
    v
Folder Selection
    |
    v
Document Retrieval
    |
    v
Context Preparation
    |
    v
LLM API Call
    |
    v
Generated Answer
```

We will introduce observability into this existing application without changing its core RAG implementation.

Our objective is to monitor:

- How long embedding generation takes.
- How long document retrieval takes.
- How much context is sent to the LLM.
- How many input and output tokens are consumed.
- How long the LLM takes to generate an answer.
- Whether any operation fails.
- How much each request costs.

Eventually, we will visualize this information using observability tools.

---

## 7. Popular Tools Used in AI Observability

| Tool | Purpose |
|---|---|
| OpenTelemetry | Collect traces, metrics and logs through instrumentation |
| Langfuse | LLM observability, tracing, evaluation and monitoring |
| Prometheus | Collect and store numerical metrics |
| Grafana | Visualize metrics through dashboards |
| Jaeger | Distributed tracing and trace visualization |

We will explore OpenTelemetry, Langfuse, Prometheus and Grafana practically in the upcoming sections.

---

## 8. Key Takeaways

- AI Observability helps us understand the internal behaviour of AI applications.
- Logs explain what happened during execution.
- Metrics help measure application performance.
- Traces help identify where time is spent during a request.
- AI applications require additional monitoring for token usage, model latency, API costs and response quality.
- Observability helps improve application performance, reliability, cost efficiency and answer quality.

**Next topic:** [**25.2 – OpenTelemetry Fundamentals**](./2_opentelemetry_fundamentals.md) — instrumentation, traces, spans, context propagation, OTLP, and Python packages.