# AI Observability and LLMOps

Chapter notes for **Souvik’s** AI learning journey (folder `25_AI_Observability_and_LLMOps`).

**Observability** — see what your LLM / RAG / agent does in production (latency, errors, tokens, cost, quality). **LLMOps** — operate and improve those apps like real software, not one-off demos.

**Status:** **Complete (4 parts).** No further sub-chapters planned here — this is the end of topic **25** for now. Deeper “explain more” Q&A lives in [`4_NAIVE_RAG_OBSERVABILITY_PROJECT/rag.md` §20](./4_NAIVE_RAG_OBSERVABILITY_PROJECT/rag.md#20-deeper-dives--questions-and-answers).

**Start here (25.1):** [`1_what_is_ai_observability_and_llmops.md`](./1_what_is_ai_observability_and_llmops.md)

**Langfuse (self-host):** [github.com/langfuse](https://github.com/langfuse) · clone [langfuse/langfuse](https://github.com/langfuse/langfuse) → e.g. `~/langfuse` + upstream `docker-compose.yml` on **Podman**

**Hands-on capstone:** topic-12 multi-doc RAG + Langfuse tracing — [`4_NAIVE_RAG_OBSERVABILITY_PROJECT/`](./4_NAIVE_RAG_OBSERVABILITY_PROJECT/) (`rag.py`, [`rag.md`](./4_NAIVE_RAG_OBSERVABILITY_PROJECT/rag.md)).

**Conventions:** theory + setup for part **N** live in **`N_*.md`** at this folder root; small setup scripts under **`0N_*`** (e.g. [`03_LANGFUSE_SETUP_PODMAN/`](./03_LANGFUSE_SETUP_PODMAN/)); the runnable app lives in [`4_NAIVE_RAG_OBSERVABILITY_PROJECT/`](./4_NAIVE_RAG_OBSERVABILITY_PROJECT/).

Related earlier chapters:

- Tokens + usage — [`3_LLMs_and_TOKENS/`](../3_LLMs_and_TOKENS/)
- Naive multi-doc RAG (baseline) — [`12_…/MULTI_DOCS_FULL_REAL_RAG_EXAMPLE/`](../12_RAG_Retrieval_Augmented_Generation/MULTI_DOCS_FULL_REAL_RAG_EXAMPLE/)
- RAGAS — [`5_ragas_evaluation.md`](../12_RAG_Retrieval_Augmented_Generation/5_ragas_evaluation.md)
- Manual metrics lab — [`24_…/LLM_Model_Evaluation_Carbon_Footprint/`](../24_SOMA_AI_CARBON_FOOTPRINT/LLM_Model_Evaluation_Carbon_Footprint/)
- Agents / MCP — [`18_AI_AGENTS_INTRO/`](../18_AI_AGENTS_INTRO/) · [`20_MCP_AGENT_LOOP/`](../20_MCP_AGENT_LOOP/)

---

## Chapter roadmap (4 parts — done)

| Part | Notes / folder | Status | Topic |
|------|----------------|--------|--------|
| **25.1** | [`1_what_is_ai_observability_and_llmops.md`](./1_what_is_ai_observability_and_llmops.md) | **Done** | AI observability fundamentals |
| **25.2** | [`2_opentelemetry_fundamentals.md`](./2_opentelemetry_fundamentals.md) | **Done (theory)** | OpenTelemetry (traces, spans, OTLP) |
| **25.3** | [`3_langfuse_setup_with_podman.md`](./3_langfuse_setup_with_podman.md) · [`03_LANGFUSE_SETUP_PODMAN/`](./03_LANGFUSE_SETUP_PODMAN/) | **Done** | Langfuse for RAG + Podman self-host |
| **25.4** | [`4_NAIVE_RAG_OBSERVABILITY_PROJECT/`](./4_NAIVE_RAG_OBSERVABILITY_PROJECT/) (`rag.py`, `rag.md`, `screenshots/`) | **Done** | Instrumented naive RAG — traces per question in Langfuse UI |

---

## Read order

| # | File | Part |
|---|------|------|
| 1 | [`1_what_is_ai_observability_and_llmops.md`](./1_what_is_ai_observability_and_llmops.md) | **25.1** — what to observe, LLMOps framing |
| 2 | [`2_opentelemetry_fundamentals.md`](./2_opentelemetry_fundamentals.md) | **25.2** — how OTel collects telemetry |
| 3 | [`3_langfuse_setup_with_podman.md`](./3_langfuse_setup_with_podman.md) | **25.3** — Langfuse stack, Podman setup, start/stop, troubleshooting |
| 4 | [`4_NAIVE_RAG_OBSERVABILITY_PROJECT/rag.md`](./4_NAIVE_RAG_OBSERVABILITY_PROJECT/rag.md) | **25.4** — line-by-line `rag.py`, sample run, Langfuse trees + §20 Q&A |

**Run the lab:** start Langfuse (`podman compose up -d` in `~/langfuse`), set OpenAI + Langfuse keys in your app `.env`, then `python rag.py` from [`4_NAIVE_RAG_OBSERVABILITY_PROJECT/`](./4_NAIVE_RAG_OBSERVABILITY_PROJECT/).

---

## 25.3 quick reference (Podman)

Full detail: [`3_langfuse_setup_with_podman.md`](./3_langfuse_setup_with_podman.md) (sections **7** = images/containers, **10** = setup, **13** = daily commands).

| Item | Location |
|------|----------|
| Clone | `git clone https://github.com/langfuse/langfuse.git` → `~/langfuse` |
| Helpers | [`03_LANGFUSE_SETUP_PODMAN/`](./03_LANGFUSE_SETUP_PODMAN/) — `create_langfuse_env.sh`, `patch_compose_for_podman_compose.sh`, `set_compose_manual_restart.sh` |
| Start | `cd ~/langfuse && podman compose up -d` |
| Health | `curl -sf http://localhost:3000/api/public/health` |
| Stop | `cd ~/langfuse && podman compose down` (data kept unless `down -v`) |
| UI | **http://localhost:3000** |

Langfuse does **not** auto-start on WSL login; use **`restart: "no"`** patch if you applied [`set_compose_manual_restart.sh`](./03_LANGFUSE_SETUP_PODMAN/set_compose_manual_restart.sh).