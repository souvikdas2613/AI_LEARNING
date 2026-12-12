# 25.3 – Langfuse Setup with Podman

**Chapter notes** for **Souvik’s** AI learning journey (`25_AI_Observability_and_LLMOps` · part **03** of **7**).

In **25.1** we learned *what* to observe. In **25.2** we learned how **OpenTelemetry** *collects* telemetry. In **25.3** we cover **why Langfuse** matters for your RAG app and how to **self-host** it with **Podman** — theory + hands-on in **one** note.

**Hands-on outcome:** local UI on **http://localhost:3000**, user/org/project, and **API keys** ready for **25.4** (no RAG code changes yet).

**Langfuse (GitHub):** [github.com/langfuse](https://github.com/langfuse) · **Self-host repo we clone:** [github.com/langfuse/langfuse](https://github.com/langfuse/langfuse) (`git clone https://github.com/langfuse/langfuse.git`)

**Docs:** [Langfuse Docker Compose](https://langfuse.com/docs/deployment/docker-compose) · [Observability overview](https://langfuse.com/docs/observability/overview)

**Helper scripts:** [`03_LANGFUSE_SETUP_PODMAN/`](./03_LANGFUSE_SETUP_PODMAN/) (`create_langfuse_env.sh`, `patch_compose_for_podman_compose.sh`)

---

## Index

| # | Topic |
|---|--------|
| 1 | [What is Langfuse?](#1-what-is-langfuse) |
| 2 | [Langfuse for your RAG app](#2-langfuse-for-your-rag-app) |
| 3 | [What you will see for one request](#3-what-you-will-see-for-one-request) |
| 4 | [Problems Langfuse helps with](#4-problems-langfuse-helps-with) |
| 5 | [Langfuse and OpenTelemetry together](#5-langfuse-and-opentelemetry-together) |
| 6 | [Do you actually need Langfuse?](#6-do-you-actually-need-langfuse) |
| 7 | [What the self-hosted stack runs](#7-what-the-self-hosted-stack-runs) |
| 8 | [Requirements](#8-requirements) |
| 9 | [Podman vs Docker Compose](#9-podman-vs-docker-compose) |
| 10 | [Step-by-step setup](#10-step-by-step-setup) |
| 11 | [First login and API keys](#11-first-login-and-api-keys) |
| 12 | [Save settings for part 25.4](#12-save-settings-for-part-254) (incl. [why pip + Podman](#why-pip-install-langfuse-if-podman-already-runs-langfuse)) |
| 13 | [Health check, disk, and daily commands](#13-health-check-disk-and-daily-commands) |
| 14 | [Troubleshooting (especially Podman)](#14-troubleshooting-especially-podman) |
| 15 | [Key takeaways and next step](#15-key-takeaways-and-next-step) |

---

## 1. What is Langfuse?

**Langfuse** is an **open-source LLM engineering platform** ([GitHub org](https://github.com/langfuse) · main app repo [langfuse/langfuse](https://github.com/langfuse/langfuse)) focused on:

- **Tracing** — see generations, tool calls, and multi-step chains  
- **Debugging** — inspect prompts, outputs, latency, and errors  
- **Evaluation** — scores and datasets (builds on ideas from RAGAS in topic 12)  
- **Analytics** — cost and usage views over time  

Think of Langfuse as the **monitoring and debugging tool** for your RAG application.

When something goes wrong or the response is slow, Langfuse helps you see **exactly** what happened inside the app — not only the final answer in the terminal.

**Layman:** the terminal shows the **answer**; Langfuse shows the **trip** (retrieve → prompt → LLM → tokens → time).

---

## 2. Langfuse for your RAG app

Suppose you ask:

> What is a neural network?

Your **Naive Multi-Folder RAG** application:

1. Receives your question.  
2. Searches multiple **folders** for relevant documents.  
3. Selects relevant chunks (or files).  
4. Sends the question and retrieved **context** to the LLM.  
5. Receives and displays the answer.

**Without Langfuse:** you might only see the final answer in your terminal.

**With Langfuse:** you can inspect the **execution** of that request.

Baseline code today (multi-**file** cosine RAG): [`12_…/MULTI_DOCS_FULL_REAL_RAG_EXAMPLE/rag.py`](../12_RAG_Retrieval_Augmented_Generation/MULTI_DOCS_FULL_REAL_RAG_EXAMPLE/rag.py) · **25.4** adds folder selection + instrumentation.

| Need | How Langfuse helps |
|------|-------------------|
| See **per-request** RAG steps | Traces / observations in the UI |
| Compare runs after prompt changes | History + filters |
| Track **tokens** and latency | Built into trace metadata |
| Prepare **25.4** | Python SDK + keys from your project |
| Stay **local** (learning) | Self-host with Podman |

---

## 3. What you will see for one request

**Example trace:** *What is a neural network?* — **Completed** (illustrative until **25.4**)

| Step | What Langfuse shows |
|------|---------------------|
| 1. User query received | Input: *What is a neural network?* |
| 2. Document retrieval | Which documents / chunks were retrieved? |
| 3. LLM generation | Which prompt and model? How many tokens? |
| 4. Final response | What answer did the model generate? |

| Field | Example value |
|--------|----------------|
| Latency | 2.4 s |
| Tokens | 850 |
| Status | Success |

*Illustrative values — not from your app until you instrument in **25.4**.*

---

## 4. Problems Langfuse helps with

| Problem | What Langfuse helps you understand |
| --- | --- |
| Slow response | Which step is consuming time? |
| Wrong answer | Was retrieval poor, or did the LLM generate a bad answer? |
| High API cost | Which model calls consume the most tokens and money? |
| Prompt changes | Did the new prompt improve or degrade responses? |
| Quality issues | Can we score and evaluate responses? |

Langfuse also supports **prompt versioning**, **evaluations**, **datasets**, **dashboards**, and **alerts** (later parts of Chapter 25).

Topic **24** prints latency / tokens / cost for one run; Langfuse does that **per request over time** with a UI.

---

## 5. Langfuse and OpenTelemetry together

```text
Naive Multi-Folder RAG (Python)
        |
        +-- OpenTelemetry SDK  ---- OTLP ---->  (optional: Collector / Jaeger)
        |
        +-- Langfuse SDK / OTel exporter  ---->  Langfuse API
                                                      |
                                                      v
                                              Langfuse UI :3000
```

| | Role |
|---|------|
| **OpenTelemetry (OTel)** | Standard **instrumentation** and telemetry **collection** ([`2_opentelemetry_fundamentals.md`](./2_opentelemetry_fundamentals.md)). |
| **Langfuse** | **AI-focused platform** to visualize, inspect, evaluate, and analyze telemetry. |

We use **both**: OTel for standard instrumentation; Langfuse as the **LLM-native** store and UI — wired in **25.4**.

---

## 6. Do you actually need Langfuse?

For a **simple** RAG app, **no** — Python **logging** / `print` (topic-12 `rag.py`) can be enough.

For **production-grade** RAG and **agents**, observability matters.

**Chapter 25:** self-host Langfuse for real-world monitoring practice.

| Option | Notes |
|--------|--------|
| **Self-host (Podman)** | ~3 GB images + volumes; use `podman compose down` when not learning |
| **[Langfuse Cloud](https://cloud.langfuse.com)** | Free tier; same API keys idea; no Podman |

---

## 7. What the self-hosted stack runs

When you run `podman compose up -d` in your [langfuse/langfuse](https://github.com/langfuse/langfuse) clone, Compose starts **seven containers** from **seven images**. Podman names them like `langfuse_langfuse-web_1`, `langfuse_postgres_1`, and so on (project name + service name).

This section is only about **that** Langfuse stack — not other Podman images you may have (MCP servers, RAG, and so on).

### 7.1 How the pieces fit together

```text
Your RAG app (25.4)                    Browser
        |                                  |
        |  HTTP: traces / public API       |  http://localhost:3000
        v                                  v
+------------------+              +------------------+
|  langfuse-web    |<------------>|  You (UI login) |
|  :3000           |              +------------------+
+--------+---------+
         | reads/writes
         v
+--------+---------+     +-------------+     +------------------+
| postgres         |     | clickhouse  |     | minio (S3 API)   |
| users, projects  |     | traces,     |     | events, media,   |
| API keys, config |     | analytics   |     | large payloads   |
+--------+---------+     +------+------+     +---------+--------+
         ^                      ^                      ^
         |                      |                      |
         +----------+-----------+----------+-----------+
                    |  langfuse-worker     |
                    |  (queues, ingestion, |
                    |   exports, jobs)     |
                    +----------+-----------+
                               |
                    +----------+-----------+
                    | redis (queues/cache) |
                    +----------------------+

langfuse-ai-gateway :3031  —  Langfuse “AI gateway” (UI features / proxy), not your RAG LLM
```

**Layman:** **web** is the door you open in the browser and the API your Python SDK talks to. **Worker** does heavy/async work behind the scenes. **Postgres** is the “address book” (orgs, users, keys). **ClickHouse** is the “flight recorder” for traces and metrics-style analytics. **MinIO** is cheap cloud-style file storage for blobs Langfuse does not keep only in the database. **Redis** is the short-term memory + job queue between web and worker.

### 7.2 Containers and images (what Podman pulled)

After `podman compose up -d`, Podman creates one **container** per **service** below. Names look like `langfuse_<service>_1` (for example `langfuse_langfuse-web_1`). Image sizes are typical on WSL after a successful pull (yours may differ slightly). Together these images use on the order of **~3.2 GB** on disk, plus **volumes** that grow when you send traces.

#### `langfuse-web`

- **Image:** `docker.langfuse.com/langfuse/langfuse:4` (~835 MB)  
- **Port:** **3000** on the host (this is what you open in the browser)

This is the main Langfuse **application**. It serves the **web UI** (login, projects, trace explorer) and the **HTTP APIs** your tools call — including the **public ingestion API** (`/api/public/...`) that the Python SDK will use in **25.4**. It handles sign-up, sessions (NextAuth), org/project settings, and creating **API keys**. It reads and writes **Postgres** for metadata and hands heavy trace processing off to the worker via **Redis**.

For your RAG lab: **yes, you need this.** It is the only service you consciously “use” day to day (`http://localhost:3000` and `LANGFUSE_HOST`).

#### `langfuse-worker`

- **Image:** `docker.langfuse.com/langfuse/langfuse-worker:4` (~630 MB)  
- **Port:** **127.0.0.1:3030** (internal; not the main UI)

This is the **background worker** for the same product as `langfuse-web`, but without a browser UI. It consumes jobs from **Redis** and runs the **ingestion pipeline** (moving observation data into **ClickHouse**), plus other async work: scheduled tasks, exports, webhooks, and processing related to evaluations. When the web API accepts a trace, much of the “make it show up in the UI” work happens here.

For your RAG lab: **yes, you need this.** If the worker is down, queues back up and traces may never appear even though the API returned success.

### Web vs worker (`langfuse-web` and `langfuse-worker`)

Both images belong to the same Langfuse release (your compose uses tag **4**). They are **two containers** so the UI and API stay fast while heavy work runs in the background.

**`langfuse-web`** is the **front door**: Next.js **UI** plus HTTP **APIs**. You open **http://localhost:3000** in the browser. In **25.4**, the Python SDK sends traces to the **public ingestion API** on port **3000** (`LANGFUSE_HOST`). The web container handles login, projects, API keys, talks to **Postgres**, and **enqueues** ingestion work on **Redis**. Think of it as **reception + dashboard** — it takes your request and shows you results.

**`langfuse-worker`** has **no browser UI**. It listens on **127.0.0.1:3030** inside the stack; you do not use that port for normal lab work. It **pulls jobs from Redis**, runs the **ingestion pipeline** into **ClickHouse**, uses **MinIO** for blobs, and handles other async jobs (exports, webhooks, eval-related processing). Think of it as the **kitchen** — it turns “trace accepted” into rows and objects you can open in the UI.

One traced RAG question after **25.4** (simplified):

```text
RAG app  --HTTP-->  langfuse-web     ("accepted")
                        |
                        v
                     redis (queue)
                        |
                        v
                  langfuse-worker  -->  clickhouse (+ minio)
                        |
                        v
              langfuse-web UI reads ClickHouse  -->  you see the trace
```

**Practical summary**

- **Different images:** `langfuse/langfuse:4` (web) vs `langfuse/langfuse-worker:4` (worker).  
- **Port you care about:** **3000** (web only).  
- **If web is down:** no UI, SDK calls fail.  
- **If worker is down:** API may still return OK, but traces **may not appear** in the UI.  
- **For 25.4:** you configure **web** (host + keys); you still must **run the worker** so traces persist.

You need **both** containers for the default self-hosted stack.

#### `langfuse-ai-gateway`

- **Image:** `docker.langfuse.com/langfuse/ai-gateway:4` (~74 MB)  
- **Port:** **3031**

This is Langfuse’s **AI gateway** — a small proxy service for **Langfuse’s own AI features inside the product** (not the OpenAI (or other) API your naive RAG app calls). It talks to `langfuse-web` and **Redis**. The web container’s health check expects a valid gateway URL in today’s compose layout, so the stack is designed to run it.

For your RAG lab: you **run** it as part of the default stack, but **25.4 RAG tracing does not send traffic through this gateway**; your app talks to port **3000** only.

#### `postgres`

- **Image:** `docker.io/library/postgres:17` (~479 MB)  
- **Port:** **127.0.0.1:5432** (localhost only)

Standard **PostgreSQL** database. Langfuse stores **relational** data here: users, organizations (e.g. your **souvik org**), projects, **API keys**, permissions, and much of the configuration that is not high-volume trace rows. It is the system of record for “who owns what project” and which keys are valid.

For your RAG lab: **yes, you need this.** Without Postgres the web UI cannot log you in or validate keys.

#### `clickhouse`

- **Image:** `clickhouse/clickhouse-server:26.3.62.3` (~908 MB)  
- **Ports:** **127.0.0.1:8123** (HTTP), **127.0.0.1:9000** (native protocol)

**ClickHouse** is an analytics-oriented **column database**. Langfuse stores **traces, spans, and observations** here — the large, append-heavy telemetry you will browse in the UI (filters, timelines, token counts). Postgres holds “account” data; ClickHouse holds “what happened on each request” at scale.

For your RAG lab: **yes, you need this.** The trace explorer is backed by ClickHouse data after the worker ingests events.

#### `redis`

- **Image:** `docker.io/library/redis:7` (~116 MB)  
- **Port:** **127.0.0.1:6379**

**Redis** is an in-memory datastore Langfuse uses as a **job queue** (BullMQ) between **web** and **worker**, plus caching and gateway-related counters (e.g. spend limits). It is not where long-term traces live; it is the “work waiting to be processed” buffer.

For your RAG lab: **yes, you need this** for the default docker-compose topology.

#### `minio`

- **Image:** `cgr.dev/chainguard/minio` (~170 MB)  
- **Ports:** **9090** (S3 API on the host), **127.0.0.1:9091** (web console)

**MinIO** provides **S3-compatible object storage** on your machine. Langfuse uploads larger blobs here — event payloads, media, optional export files — under buckets/prefixes such as `events/` and `media/`, instead of stuffing everything into Postgres or ClickHouse rows. In production you might replace MinIO with real AWS S3; in self-host compose, MinIO is the stand-in.

For your RAG lab: **yes** with the stock compose file; the web and worker images are configured to talk to `http://minio:9000` inside the Podman network.

List what is on your machine:

```bash
cd ~/langfuse
podman compose ps -a
podman compose config --images
podman images --format '{{.Repository}}:{{.Tag}}\t{{.Size}}' | grep -iE 'langfuse|clickhouse|postgres|minio|redis'
```

### 7.3 Persistent volumes (data that survives `podman compose down`)

`docker compose down` **without** `-v` stops containers but **keeps** data. `podman compose down -v` **wipes** these volumes (you would need to sign up again).

| Volume name (typical) | Used by | What is stored |
|------------------------|---------|----------------|
| `langfuse_postgres_data` | postgres | Users, org **souvik org**, projects, API keys |
| `langfuse_clickhouse_data` | clickhouse | Trace / observation data |
| `langfuse_clickhouse_logs` | clickhouse | ClickHouse server logs |
| `langfuse_minio_data` | minio | S3 buckets (`langfuse` bucket, blobs) |
| `langfuse_redis_data` | redis | Queue state (usually smaller; can be rebuilt, but keep volume for smooth restarts) |

### 7.4 What you touch vs what stays internal

| You interact with | You usually ignore |
|-------------------|-------------------|
| **http://localhost:3000** — Langfuse UI | Postgres / ClickHouse / Redis ports on **127.0.0.1** |
| **Public + secret API keys** in project settings | **langfuse-worker** port **3030** |
| **25.4:** `LANGFUSE_HOST=http://localhost:3000` in RAG `.env` | MinIO console **9091** (unless debugging uploads) |
| Optional: **http://localhost:9090** if debugging S3/MinIO | **langfuse-ai-gateway** unless you use Langfuse AI gateway features |

For **Chapter 25.4**, your Python app only needs the **web** service’s HTTP API on port **3000**. The other six services exist because Langfuse is a full product, not a single static HTML file.

### 7.5 Can you run fewer containers?

| Idea | Reality |
|------|---------|
| “Only **langfuse-web** for the lab” | **No** — upstream compose expects Postgres, ClickHouse, Redis, MinIO, worker, and (today) ai-gateway for a working install. |
| Skip **ai-gateway** | Not supported in the default file without editing compose and accepting degraded/500 health until you know Langfuse’s gateway env vars; easier to leave it running (~74 MB image). |
| Use Langfuse Cloud instead | **Zero** local containers — same SDK keys pattern, no Podman disk use. |

### 7.6 Sizing and where the clone lives

Official guidance: ~**4 CPU**, **16 GiB RAM**, **~100 GiB disk** for comfortable self-hosting. On WSL laptops, expect noticeable RAM use while all seven are up; use `podman compose down` when you are not learning ([section 13](#13-health-check-disk-and-daily-commands)).

We **do not** vendor Langfuse inside `AI_LEARNING` — clone once (e.g. `~/langfuse`) and point Podman at that upstream [`docker-compose.yml`](https://github.com/langfuse/langfuse/blob/main/docker-compose.yml).

---

## 8. Requirements

| Tool | Purpose |
|------|---------|
| **git** | Clone [langfuse/langfuse](https://github.com/langfuse/langfuse) |
| **openssl** | Generate secrets for `.env` |
| **Podman** + **compose** | `podman compose` or `podman-compose` |
| **curl** | Health check |

```bash
podman --version
podman compose version
```

---

## 9. Podman vs Docker Compose

| Topic | Note |
|-------|------|
| **Compose file** | Upstream **`docker-compose.yml`** from [langfuse/langfuse](https://github.com/langfuse/langfuse) |
| **Command** | `podman compose up -d` |
| **Image pulls** | Qualified image names (`docker.langfuse.com/...`) — [langfuse#7667](https://github.com/langfuse/langfuse/issues/7667) |
| **podman-compose 1.x** | Often breaks `${VAR:-default}` — run [`patch_compose_for_podman_compose.sh`](./03_LANGFUSE_SETUP_PODMAN/patch_compose_for_podman_compose.sh) |
| **WSL2** | Run Podman in the same distro as your Python env |

---

## 10. Step-by-step setup

### 10.1 Clone Langfuse

```bash
git clone https://github.com/langfuse/langfuse.git
cd langfuse
```

### 10.2 Create `.env` secrets

From **`~/langfuse`**:

```bash
bash ~/PERSONAL/AI_LEARNING/AI_LEARNING/25_AI_Observability_and_LLMOps/03_LANGFUSE_SETUP_PODMAN/create_langfuse_env.sh
```

Or copy `create_langfuse_env.sh` into `~/langfuse` and run `./create_langfuse_env.sh` (**bash**, not plain `sh` on an old copy).

Run **`patch_compose_for_podman_compose.sh`** from the same directory if pulls fail with `invalid reference format`.

Rules: no spaces around `=` in `.env`; matching Postgres / MinIO passwords; `podman compose down -v` if you change secrets after first boot.

### 10.3 Start the stack

```bash
cd ~/langfuse
podman compose up -d
```

### 10.4 Wait until healthy

```bash
ok=
for i in $(seq 1 60); do
  curl -sf http://localhost:3000/api/public/health && { ok=1; break; }
  sleep 5
done
[ -n "$ok" ] || echo "Not ready — check: podman compose logs langfuse-web"
```

Success: `{"status":"OK","version":"..."}`.

### 10.5 Open the UI

**http://localhost:3000** — **Sign up** (no default password). First user is admin for this instance.

---

## 11. First login and API keys

1. Create an **Organization** (e.g. `souvik org`).  
2. Create a **Project**.  
3. **Project → Settings → API Keys** → create **public** (`pk-lf-...`) and **secret** (`sk-lf-...`) keys.

Keep the secret key out of git (like `OPENAI_API_KEY`).

---

## 12. Save settings for part 25.4

In your **RAG app** `.env` in [`4_NAIVE_RAG_OBSERVABILITY_PROJECT/`](./4_NAIVE_RAG_OBSERVABILITY_PROJECT/) (not `~/langfuse/.env`):

```bash
LANGFUSE_HOST=http://localhost:3000
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
```

**25.4** sends traces from Naive Multi-Folder RAG using these values.

### Why `pip install langfuse` if Podman already runs Langfuse?

**Docs:** [Langfuse SDK overview](https://langfuse.com/docs/observability/sdk/overview)

The confusion is **Langfuse Server** vs **Langfuse Python SDK**. They are **two different components** — not duplicate installs.

#### 1. Langfuse Server — runs in Podman

- **Podman containers** (your 25.3 stack): Langfuse UI, Postgres, Redis, ClickHouse, MinIO, worker, ai-gateway, and so on.  
- **Purpose:** **store** and **display** observability data (traces, generations, scores).  
- **You open:** **http://localhost:3000** in the browser.

#### 2. Langfuse Python SDK — `pip install langfuse`

- Runs in **your Python RAG app** ([`4_NAIVE_RAG_OBSERVABILITY_PROJECT/rag.py`](./4_NAIVE_RAG_OBSERVABILITY_PROJECT/rag.py)), same env as `python rag.py` (e.g. `my-proj`).  
- **Purpose:** **instrument** your code (`get_client`, `@observe`) and **send** traces, model usage, latency, and errors to the server over **HTTP**.  
- **Connection:** SDK → **`http://localhost:3000`** (Langfuse public ingestion API on **langfuse-web**).

```text
Your RAG (python rag.py)
    │  pip package: langfuse
    │  @observe, flush
    ▼
HTTP  →  Langfuse Server (Podman)  →  worker / ClickHouse / UI
         localhost:3000
```

#### Why we need both

| Component | Purpose |
|-----------|---------|
| **Podman + Langfuse containers** | Host the observability **platform** (server + UI + storage) |
| **`pip install langfuse`** | Instrument **your Python code** and send data to that platform |
| **OpenAI Python SDK** (`openai`) | Still does embedding and LLM API calls — separate from Langfuse |

**Simple analogy:** Podman Langfuse = **monitoring server**. Pip Langfuse = **monitoring agent** in your application. Yes, you need **both**.

**Also:** `podman compose` only **manages containers** — it does **not** instrument `rag.py`. Only the Python SDK (or manual HTTP/OTel) can do that.

**Chapter setup:** Podman for Langfuse **server** · pip for Langfuse **SDK** · then instrument existing **`rag.py`** (25.4).

```text
  ┌─────────────────────────────────────┐
  │  WSL — python rag.py                │
  │    openai SDK  →  api.openai.com   │
  │    langfuse SDK →  localhost:3000   │
  └─────────────────────────────────────┘
           │
           ▼
  Podman: langfuse-web, worker, postgres, clickhouse, …
```

Same pattern elsewhere: **Postgres container** + **`psycopg2` in app** · **MinIO** + **S3 client** · **Langfuse server** + **`langfuse` pip package**.

**Cloud vs self-host:** same SDK code; only `LANGFUSE_BASE_URL` / `LANGFUSE_HOST` and project keys change ([Docker Compose deployment](https://langfuse.com/docs/deployment/docker-compose)).

---

## 13. Health check, disk, and daily commands

| Action | Command (from `~/langfuse`) |
|--------|----------------------------|
| Status | `podman compose ps` |
| Logs (web) | `podman compose logs -f langfuse-web` |
| Stop | `podman compose down` |
| Stop + wipe data | `podman compose down -v` |
| Upgrade | `podman compose up -d --pull always` |

**Disk check:**

```bash
podman system df
for v in $(podman volume ls -q | grep langfuse); do
  echo -n "$v: "
  podman run --rm -v "$v":/v:ro docker.io/library/alpine du -sh /v
done
du -sh ~/.local/share/containers/storage ~/langfuse
```

**Safe prune (dangling layers):** `podman image prune -f`

| Volume | Grows with |
|--------|------------|
| ClickHouse | Traces / analytics |
| Postgres | Users, projects |
| MinIO | Media / blobs |

### WSL: why `localhost:3000` still works after you “close WSL”

Closing **Cursor** or a **WSL terminal** does **not** stop the Linux VM. While WSL is still running, Podman keeps your containers up and Windows still forwards **localhost** into WSL — so the Langfuse UI can keep loading.

Upstream [`docker-compose.yml`](https://github.com/langfuse/langfuse/blob/main/docker-compose.yml) sets **`restart: always`** on every service. That does **not** start Langfuse on a fresh WSL boot by itself, but it **does** bring containers back whenever Podman restarts them (and they stay running until you stop them).

| Goal | What to do |
|------|------------|
| **Stop Langfuse now** (free RAM/CPU) | `cd ~/langfuse && podman compose down` |
| **Really shut down WSL** (stops all Linux containers) | In **Windows** PowerShell or CMD: `wsl --shutdown` |
| **Manual start only** (lab) | Run [`set_compose_manual_restart.sh`](./03_LANGFUSE_SETUP_PODMAN/set_compose_manual_restart.sh) in `~/langfuse`, then `podman compose down`. Later: `podman compose up -d` only when you want the UI. |
| **Start stack** | `cd ~/langfuse && podman compose up -d` |

Nothing in this chapter auto-runs `podman compose` on shell login — you control **up** / **down**.

---

## 14. Troubleshooting (especially Podman)

| Symptom | What to try |
|---------|-------------|
| **`invalid reference format`** | Run [`patch_compose_for_podman_compose.sh`](./03_LANGFUSE_SETUP_PODMAN/patch_compose_for_podman_compose.sh); add `LANGFUSE_IMAGE_TAG=4` to `.env` is **not** enough alone. |
| **Health `500` — `LANGFUSE_AI_GATEWAY_PUBLIC_URL: Invalid URL`** | Web env may be `http://localhost:3031}` (**stray `}`**). Patch compose: literal `LANGFUSE_AI_GATEWAY_PUBLIC_URL: http://localhost:3031`; recreate web. |
| **Health never OK** | Wait 2–5 min; `podman compose logs langfuse-web`. |
| **Login redirect loops** | `NEXTAUTH_URL` must match browser URL exactly. |
| **WSL OOM** | Increase WSL memory; `podman compose down` when idle. |

[Langfuse troubleshooting](https://langfuse.com/self-hosting/troubleshooting-and-faq)

---

## 15. Key takeaways and next step

- **Langfuse** = LLM observability UI (traces, debugging, evals) — [github.com/langfuse](https://github.com/langfuse).  
- **Deploy:** clone [langfuse/langfuse](https://github.com/langfuse/langfuse) → `.env` → `podman compose up -d`.  
- **Sign up** → org → project → **API keys** → save for RAG `.env`.  
- **OTel** collects; **Langfuse** helps you **see** LLM/RAG behaviour.  
- **Next:** **25.4 – Instrumenting the naive RAG application** — full execution trace in the dashboard without changing core RAG logic.

**Previous:** [`2_opentelemetry_fundamentals.md`](./2_opentelemetry_fundamentals.md) · **Chapter:** [`README.md`](./README.md)