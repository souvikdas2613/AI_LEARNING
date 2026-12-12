# LLM model evaluation — carbon footprint (topic 24)

**Folder:** `LLM_Model_Evaluation_Carbon_Footprint/` under [`24_SOMA_AI_CARBON_FOOTPRINT`](../).  
**Files here:** `LLM_Model_Evaluation_carbon_footprint.py` + **`LLM_Model_Evaluation_carbon_footprint.md`** (this guide — flow diagrams + **code reference**).

**Full repo** (requirements, `.env.example`, license): [github.com/souvikdas2613/LLM_Model_Evaluation](https://github.com/souvikdas2613/LLM_Model_Evaluation)

A practice AI project that compares **two LLMs side by side** on the **same questions**:

- **OpenAI** (cloud API)
- **Red Hat Granite** (OpenAI-compatible API)

You run one script → each question is asked to both models → you see **all answers first**, then **latency**, **tokens / cost**, and **estimated CO₂e** tables.

Theory notes: [`1_what_is_soma_ai_carbon_footprint.md`](../1_what_is_soma_ai_carbon_footprint.md) · SOMA formula: [somaai.earth](https://somaai.earth/ai-footprint/how-to/llm-token-co2e-formula)

---

## What it does

1. Loads secrets from `.env`
2. Prints which OpenAI model is loaded
3. Prints Granite base URL + model
4. Checks that required settings exist
5. Creates an **OpenAI client** (timeout 45s)
6. Creates a **Granite client** (same OpenAI SDK, different `base_url`, timeout 45s)
7. Asks **3 questions** to both models
8. Prints **OpenAI + Granite answers for every question**
9. Prints a **latency comparison table**
10. Prints a **tokens / cost table** (with totals)
11. Prints an **estimated CO₂e table** (SAEF / SOMA AI, with totals)

---

## Program flow — how the script runs (topic 24)

End-to-end path from `python LLM_Model_Evaluation_carbon_footprint.py` to the last table.

```mermaid
flowchart TD
    A[Start: __main__ calls main] --> B[load_dotenv: read .env]
    B --> C[Read OpenAI + Granite keys, models, URLs]
    C --> D[Set $/1M price constants]
    D --> E[SAEF: SAEF_REGION + resolve model class A/B/C per provider]
    E --> F[Print SAEF assumptions to terminal]
    F --> G{All required .env vars set?}
    G -->|no| H[raise ValueError — stop]
    G -->|yes| I[Create openai_client + granite_client timeout 45s]
    I --> J[main: loop 3 questions]
    J --> K[ask_openai question]
    J --> L[ask_granite question]
    K --> M[Append one result dict: answers, latency, tokens, cost, co2e_kg]
    L --> M
    M --> J
    J --> N[display_results]
    N --> O[1 Print all answers]
    O --> P[2 Latency table]
    P --> Q[3 Tokens / cost table]
    Q --> R[4 Estimated CO₂e table + SAEF footnote]
    R --> S[End]
```

**Layman:** load secrets → declare **money** rates and **carbon** assumptions → call both APIs for each question → print human-readable scoreboards in a fixed order (answers first, numbers last).

---

## SOMA AI / SAEF — how we applied the logic

Carbon is handled **the same way as cost**: the API gives **tokens**; your code applies a **published formula** with **stated assumptions**. SAEF numbers are **estimates**, not a meter on your HTTP request.

### Per API call (inside `ask_openai` / `ask_granite`)

```mermaid
flowchart LR
    subgraph api [Cloud API]
        R[chat.completions.create]
    end
    subgraph extract [Your code]
        U[get_usage: prompt + completion + total tokens]
        T[time.perf_counter: latency]
        C[estimate_cost_usd]
        E[estimate_co2e_kg]
    end
    R --> U
    R --> T
    U --> C
    U --> E
    C --> OUT[Return dict: answer, latency, tokens, cost_usd, co2e_kg]
    E --> OUT
```

### What `estimate_co2e_kg` does

| Step | Logic |
|------|--------|
| 1 | Inputs: `prompt_tokens`, `completion_tokens`, **model class** (A/B/C), **region** (e.g. `us-east-1`) |
| 2 | If **`pip install saef`**: `saef.estimate(input_tokens=…, output_tokens=…, model_class=…, region=…)` → `kg_co2e` (full SAEF split: input vs output weights) |
| 3 | If **no saef package**: `(prompt + completion) / 1_000_000 × F` using built-in **fallback F** table (SAEF v3.8.0) |
| 4 | If both token counts are 0 | return `None` (shows as `n/a` in the table) |

**Model class** comes from `resolve_saef_model_class`:

1. `.env` override (`SAEF_OPENAI_MODEL_CLASS` / `SAEF_GRANITE_MODEL_CLASS`) if set  
2. Else `saef.model_class_for(your model name)` when `saef` is installed  
3. Else default **`A`**

**Region** comes from `SAEF_REGION` in `.env`, default **`us-east-1`**. Same region for OpenAI and Granite keeps the comparison fair (you are mostly comparing **tokens × class**, not guessing two data centres).

At startup the script **prints** dataset version, region, and both classes so you can verify assumptions before any paid API call.

### Parallel formulas (cost vs carbon)

```text
COST (USD):
  (prompt_tokens / 1_000_000) × input_price_per_1M
+ (completion_tokens / 1_000_000) × output_price_per_1M

CARBON (kg CO₂e) — with saef installed:
  saef.estimate(prompt_tokens as input, completion_tokens as output, class, region)

CARBON (kg CO₂e) — fallback:
  (prompt_tokens + completion_tokens) / 1_000_000 × F(class, region)
```

### Where results land

| Stage | Function | Stored keys (per question) |
|-------|----------|----------------------------|
| OpenAI call | `ask_openai` | `openai_co2e_kg`, `openai_cost_usd`, tokens, latency, answer |
| Granite call | `ask_granite` | `granite_co2e_kg`, … |
| Report | `display_results` | Sums CO₂e into **TOTAL** row; footer cites region + classes + dataset |

---

## Code reference — read the `.py` with notes

Use this section when you open `LLM_Model_Evaluation_carbon_footprint.py` in the IDE: each block links **line numbers** to plain-language meaning.  
When we add features or you ask “explain this part,” new subsections go here (same style) so the MD stays the **single reference** for the script.

### Index (by line range)

| Lines | Topic |
|-------|--------|
| [75–85](#code-ref-lines-75-85-saef_region-and-fallback-f) | `SAEF_REGION` + `_SAEF_FALLBACK_F_PER_1M` |
| [169–199](#code-ref-lines-169-199-get_usage) | `get_usage(response)` — read token counts from the API |
| [~290](#code-ref-usage--get_usageresponse-in-ask_openai) | `usage = get_usage(response)` at the call site |
| [98–111](#code-ref-lines-98-111-resolve_saef_model_class) | `resolve_saef_model_class` helper |
| [113–120](#code-ref-lines-113-120-openai_saef_class-and-granite_saef_class) | `OPENAI_SAEF_CLASS` + `GRANITE_SAEF_CLASS` |
| [227–257](#code-ref-lines-227-257-estimate_co2e_kg-fallback-return) | `estimate_co2e_kg` — fallback `return round((billed / 1_000_000) * factor, 9)` |

---

### Code ref: lines 75–85 — `SAEF_REGION` and fallback F

**Source in repo:**

```75:85:LLM_Model_Evaluation_carbon_footprint.py
SAEF_REGION = os.getenv("SAEF_REGION") or "us-east-1"

# kg CO₂e per 1M billed tokens (one-line check values; SAEF v3.8.0)
_SAEF_FALLBACK_F_PER_1M = {
    ("A", "us-east-1"): 0.007354,
    ("A", "eu-north-1"): 0.001799,
    ("B", "us-east-1"): 0.024624,
    ("B", "eu-north-1"): 0.006879,
    ("C", "us-east-1"): 0.094224,
    ("C", "eu-north-1"): 0.027735,
}
```

#### Line 75 — `SAEF_REGION`

```python
SAEF_REGION = os.getenv("SAEF_REGION") or "us-east-1"
```

| Piece | Meaning |
|--------|---------|
| `os.getenv("SAEF_REGION")` | Read optional region from `.env` |
| `or "us-east-1"` | If missing or empty, default to **`us-east-1`** (US East cloud region) |

**Why it matters:** SAEF turns tokens into CO₂e using **grid carbon intensity** for that region. A cleaner grid (e.g. `eu-north-1`) → lower electricity CO₂e for the **same tokens**. This script uses **one** region for **both** OpenAI and Granite so the A/B comparison is fair (you mostly compare **tokens × class**, not two guessed data centres).

Optional `.env`:

```env
SAEF_REGION=eu-north-1
```

Used later in `estimate_co2e_kg(..., region=SAEF_REGION)` and in the CO₂e table footnote.

#### Lines 77–85 — `_SAEF_FALLBACK_F_PER_1M`

This dictionary stores combined emission factors **F** for the **one-line** SAEF shortcut:

```text
kg CO₂e ≈ (total_billed_tokens / 1_000_000) × F
```

| Key part | Meaning |
|----------|---------|
| `"A"`, `"B"`, `"C"` | SAEF **model class** — small / mid / frontier (energy per token differs) |
| `"us-east-1"`, `"eu-north-1"` | **Region** (which electricity grid) |

| Value | Meaning |
|--------|---------|
| e.g. `0.007354` | **kg CO₂e per 1 million billed tokens** (SAEF total: electricity + modelled hardware / DC / training share), dataset **v3.8.0** |

**Worked example:** class **A**, **us-east-1**, `F = 0.007354` → 1,000,000 tokens ≈ **0.00735 kg** CO₂e (~7.4 grams).

**Leading underscore `_`:** convention for “internal to this file.” You normally change assumptions via `.env` (`SAEF_REGION`, class overrides), not by editing this dict — unless you refresh factors after a new SAEF release.

#### When this table runs

| Situation | Carbon math |
|-----------|-------------|
| `pip install saef` and `saef.estimate(...)` succeeds | Full SAEF split (input vs output token weights) — **preferred** |
| No `saef`, or `estimate` fails | Look up `(model_class, SAEF_REGION)` in `_SAEF_FALLBACK_F_PER_1M`, then `(prompt + completion) / 1e6 × F` |

**Tied logic elsewhere in the file (not shown above):**

- **Model class** → `OPENAI_SAEF_CLASS` / `GRANITE_SAEF_CLASS` from `resolve_saef_model_class` (lines 94–117).
- **Lookup** → inside `estimate_co2e_kg` when fallback path is used.

**One sentence:** line **75** picks the **grid**; lines **78–85** are the **backup kg CO₂e per million tokens** table by **class + region** when the `saef` package is not used (or fails).

---

### Code ref: lines 169–199 — `get_usage`

**Source in repo:**

```169:199:LLM_Model_Evaluation_carbon_footprint.py
def get_usage(response):
    """Read token counts from an OpenAI-style response."""

    try:
        usage = response.usage
    except Exception:
        usage = None

    if usage is None:
        return {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
        }

    prompt_tokens = usage.prompt_tokens
    completion_tokens = usage.completion_tokens
    total_tokens = usage.total_tokens

    if prompt_tokens is None:
        prompt_tokens = 0
    if completion_tokens is None:
        completion_tokens = 0
    if total_tokens is None:
        total_tokens = 0

    return {
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": total_tokens,
    }
```

#### What problem it solves

After `chat.completions.create(...)`, the SDK returns a **`response` object**. Billing and footprint math need **how many tokens** were used. The provider attaches that on **`response.usage`**.

`get_usage` is a small **adapter**: turn the SDK object into a plain **Python dict** your code can rely on — with **safe defaults** if usage is missing.

#### Step by step

| Step | Code | Meaning |
|------|------|---------|
| 1 | `response.usage` | OpenAI-style APIs expose usage here (not `response["usage"]` — it is an **object**, not a JSON dict). |
| 2 | `try` / `except` | If `response` is weird or has no `.usage`, set `usage = None` instead of crashing. |
| 3 | `usage is None` | Return all zeros — same shape as a real success. |
| 4 | `.prompt_tokens`, etc. | **Input** = prompt; **completion** = model output; **total** = sum (what providers usually report). |
| 5 | `if … is None: … = 0` | Some gateways return `usage` but leave a field empty; coerce to `0`. |
| 6 | `return { … }` | Always the **same three keys** so `ask_openai` can do `usage["prompt_tokens"]` every time. |

#### Field meanings (for cost + CO₂e)

| Key | Typical meaning | Used by |
|-----|-----------------|---------|
| `prompt_tokens` | Tokens in your question (and any context sent as input) | `estimate_cost_usd` (input price), `estimate_co2e_kg` (SAEF input weight) |
| `completion_tokens` | Tokens in the model’s answer | `estimate_cost_usd` (output price), `estimate_co2e_kg` (output weight) |
| `total_tokens` | prompt + completion (reported total) | Token columns in the results table |

**Layman:** the API answers with text **and** a **receipt** (`usage`). `get_usage` copies that receipt into a simple dict.

---

### Code ref: `usage = get_usage(response)` in `ask_openai`

**Typical call site (same pattern in `ask_granite`):**

```279:308:LLM_Model_Evaluation_carbon_footprint.py
    try:
        response = openai_client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": question,
                }
            ],
        )
        answer = response.choices[0].message.content
        usage = get_usage(response)
        error = None
    except Exception as exc:
        answer = None
        error = str(exc)

    latency = time.perf_counter() - start_time
    cost = estimate_cost_usd(
        usage["prompt_tokens"],
        usage["completion_tokens"],
        ...
    )
    co2e_kg = estimate_co2e_kg(
        usage["prompt_tokens"],
        usage["completion_tokens"],
        ...
    )
```

#### Flow in one picture

```text
response  (from API)
    |
    +-- response.choices[0].message.content  -->  answer text (print to user)
    |
    +-- get_usage(response)  -->  usage dict
              |
              +--> estimate_cost_usd(prompt, completion, ...)
              +--> estimate_co2e_kg(prompt, completion, ...)
              +--> return { ..., prompt_tokens, completion_tokens, total_tokens }
```

#### Why `usage` is set **before** the `try` block ends — and still safe on error

At the start of `ask_openai`, `usage` is already:

```python
usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
```

If the API **throws** (bad key, timeout), the `except` branch runs and **does not** call `get_usage`. The old zero dict is still in `usage`, so `estimate_cost_usd` / `estimate_co2e_kg` run without `NameError` and show **0 tokens** / low cost / low CO₂e for that failed row (and the answer table shows `ERROR`).

If the API **succeeds**, `usage = get_usage(response)` **replaces** that placeholder with real token counts from the provider.

**One sentence:** `usage = get_usage(response)` means **“pull the token receipt off the API response so we can compute cost, CO₂e, and table totals.”**

---

### Code ref: lines 98–111 — `resolve_saef_model_class`

**Source in repo:**

```98:111:LLM_Model_Evaluation_carbon_footprint.py
def resolve_saef_model_class(model_name, env_override_key):
    """Map API model id → SAEF class A/B/C; optional .env override."""

    override = os.getenv(env_override_key)
    if override:
        return override.strip().upper()

    if saef is not None:
        try:
            return saef.model_class_for(model_name)
        except Exception:
            pass

    return "A"
```

SAEF does not read your exact API string (`gpt-4.1-nano`, `granite-4-0-h-tiny`, …) on every formula line. It uses a **size band**: **A** (smaller), **B** (mid), **C** (frontier). Bigger class → more energy per token → higher CO₂e for the same token count.

This function picks **A**, **B**, or **C** in priority order:

| Priority | Source | Example |
|----------|--------|---------|
| 1 | `.env` override (`env_override_key`) | `SAEF_GRANITE_MODEL_CLASS=A` wins over auto-map |
| 2 | `saef.model_class_for(model_name)` if `pip install saef` | `gpt-4.1-nano` → often **A** |
| 3 | Default | **`A`** if nothing else works |

`model_name` is the string from `.env` (`OPENAI_MODEL` / `GRANITE_MODEL`). Empty string is OK — you fall through to default **A**.

---

### Code ref: lines 113–120 — `OPENAI_SAEF_CLASS` and `GRANITE_SAEF_CLASS`

**Source in repo:**

```113:120:LLM_Model_Evaluation_carbon_footprint.py
OPENAI_SAEF_CLASS = resolve_saef_model_class(
    OPENAI_MODEL or "",
    "SAEF_OPENAI_MODEL_CLASS",
)
GRANITE_SAEF_CLASS = resolve_saef_model_class(
    GRANITE_MODEL or "",
    "SAEF_GRANITE_MODEL_CLASS",
)
```

#### What these two lines do

They run **once at import / startup** (before any API call) and store the SAEF class for each provider:

| Variable | First argument | Second argument (`.env` key) |
|----------|----------------|------------------------------|
| `OPENAI_SAEF_CLASS` | `OPENAI_MODEL` or `MODEL_NAME` | `SAEF_OPENAI_MODEL_CLASS` |
| `GRANITE_SAEF_CLASS` | `REDHAT_GRANITE_MODEL` value | `SAEF_GRANITE_MODEL_CLASS` |

`OPENAI_MODEL or ""` avoids passing `None` into the helper if the variable were missing (validation below would still stop the script).

#### Why two variables (not one class for both)?

OpenAI and Granite can be **different sizes** in SAEF’s tables. Same token counts with class **A** vs **C** give very different CO₂e. Split constants let each API use the right band while still sharing the same **`SAEF_REGION`** (grid).

#### Where they are used later

Passed into `estimate_co2e_kg` inside each ask function:

```text
ask_openai  → estimate_co2e_kg(..., OPENAI_SAEF_CLASS, SAEF_REGION)
ask_granite → estimate_co2e_kg(..., GRANITE_SAEF_CLASS, SAEF_REGION)
```

Printed right after (lines 123–127) so you can verify assumptions in the terminal before spending tokens.

#### Practical `.env` example

```env
MODEL_NAME=gpt-4.1-nano
REDHAT_GRANITE_MODEL=granite-4-0-h-tiny

SAEF_REGION=us-east-1
# Optional — force both treated as small class for learning:
# SAEF_GRANITE_MODEL_CLASS=A
```

**Note:** SAEF’s auto-map may assign `granite-4-0-h-tiny` to class **C** even though the name says “tiny”. If that looks wrong for your demo, set `SAEF_GRANITE_MODEL_CLASS=A` (or **B**) explicitly.

**One sentence:** lines **113–120** freeze **which SAEF size bucket (A/B/C)** each provider uses for every CO₂e estimate in the run.

#### FAQ: why startup shows `OpenAI model class: A` and `Granite model class: C`?

That text is **not** guessing from the words “nano” or “tiny” in Python. It is whatever `resolve_saef_model_class` returned using the **SAEF model table** inside the `saef` package (when installed).

Typical mapping with **SAEF v3.8.0** (`saef.model_class_for`):

| Your `.env` model id (examples) | SAEF class | Why you might expect otherwise |
|---------------------------------|------------|--------------------------------|
| `gpt-4.1-nano` | **A** | Matches “small / nano” in the name |
| `granite-4-0-h-tiny` | **C** | Name says *tiny*, but SAEF classifies this id as **frontier band C** (energy factors for that row in their dataset) |
| `granite-3.3-8b-instruct` | **A** | Older Granite 3.x ids often map to **A** |

**Layman:** SAEF uses a **lookup table** from **model id string → A/B/C**. Red Hat’s marketing name and SAEF’s bucket are not always the same thing.

**Effect on your tables:** class **C** uses a much larger **F** (kg CO₂e per million tokens) than class **A** at the same `SAEF_REGION`, so Granite CO₂e can look **higher than OpenAI** even when Granite uses **fewer tokens** — partly **classification**, not only “who polluted more.”

**What to do for a fair “both small models” learning run:**

```env
SAEF_GRANITE_MODEL_CLASS=A
```

(or pick **B** if you deliberately want mid-size factors). Re-run and confirm the printed line changes to `Granite model class: A`.

**What to do for “trust SAEF’s table”:** leave overrides unset and document in your notes: *“CO₂e uses SAEF auto-map; Granite id maps to C.”*

---

### Code ref: lines 227–257 — `estimate_co2e_kg` fallback return

This is the **backup path** inside `estimate_co2e_kg` when `saef.estimate(...)` is not used (no package) or fails. The line you asked about is the **one-line SAEF formula** in code form.

**Source in repo:**

```250:257:LLM_Model_Evaluation_carbon_footprint.py
    factor = _SAEF_FALLBACK_F_PER_1M.get((model_class, region))
    if factor is None:
        factor = _SAEF_FALLBACK_F_PER_1M.get((model_class, "us-east-1"))
    if factor is None:
        return None

    billed = prompt_tokens + completion_tokens
    return round((billed / 1_000_000) * factor, 9)
```

#### The formula (same idea as cost per million tokens)

```text
kg CO₂e = (billed_tokens / 1_000_000) × factor
```

| Symbol | In this function |
|--------|------------------|
| `billed` | `prompt_tokens + completion_tokens` — total tokens for this API call |
| `1_000_000` | One **million** (Python allows `1_000_000` — same as `1000000`) |
| `factor` | **F** from `_SAEF_FALLBACK_F_PER_1M[(class, region)]` — **kg CO₂e per 1M billed tokens** |

**Layman:** `factor` is “grams-style pollution **per million tokens**” for that model band + grid; you only used `billed` tokens, so you take the **fraction of a million** and multiply.

#### Piece by piece: `return round((billed / 1_000_000) * factor, 9)`

| Piece | Role |
|-------|------|
| `billed / 1_000_000` | Scale tokens to “how many millions” (e.g. 500 tokens → `0.0005`) |
| `* factor` | Apply SAEF **kg per million** → result is **kg CO₂e** |
| `round(..., 9)` | Keep 9 decimal places — token counts are small, so kg is often tiny (e.g. `0.000001234`); rounding avoids float noise |
| `return` | Value becomes `co2e_kg` in `ask_openai` / `ask_granite` |

#### Numeric example

Assume:

- `prompt_tokens = 20`, `completion_tokens = 180` → `billed = 200`
- class **A**, `us-east-1` → `factor = 0.007354` kg CO₂e per 1M tokens

```text
(200 / 1_000_000) × 0.007354
= 0.0002 × 0.007354
= 0.0000014708 kg CO₂e
≈ 1.47 mg CO₂e after rounding
```

(`format_co2e_kg` may show **mg** when kg &lt; 0.001.)

#### How this differs from the `saef` path above it

| Path | Lines | Input vs output |
|------|-------|-----------------|
| **`saef.estimate(...)`** | 238–246 | Separate **input** and **output** token weights (more accurate) |
| **Fallback** | 256–257 | Treats all tokens as one **billed** total × **F** (simpler; matches SAEF one-line docs) |

Both paths use `round(..., 9)` on the way out for consistency.

**One sentence:** `return round((billed / 1_000_000) * factor, 9)` means **“estimated kilograms of CO₂e = (total tokens ÷ one million) × SAEF factor F, rounded for display math.”**

---

## Architecture (simple)

```text
                         .env
        (API keys, models, optional SAEF_REGION / class overrides)
                            |
                            v
                 LLM_Model_Evaluation_carbon_footprint.py
                            |
              +-------------+-------------+
              |                           |
              v                           v
         OpenAI client              Granite client
         (default URL)              (custom base_url)
              |                           |
              +-------------+-------------+
                            |
                            v
              1) Print ALL answers (both LLMs)
              2) Print LATENCY TABLE
              3) Print TOKENS / COST TABLE
              4) Print ESTIMATED CO₂e TABLE (SAEF)
```

**Rule of thumb used in this project**

| Job | Who does it |
|-----|-------------|
| Generate answers | **Each LLM** |
| Measure speed (latency) | **Your Python code** (`time.perf_counter`) |
| Count tokens | **API response** (`response.usage`) |
| Estimate cost | **Your Python code** (tokens × $/1M rates) |
| Estimate CO₂e | **Your Python code** + **SAEF** (`saef` package or fallback **F**) |
| Decide which answer is “better” | **You** (read both answers) |

---

## Requirements

- Python 3.10+ recommended
- [OpenAI API key](https://platform.openai.com/api-keys)
- Red Hat Granite access through an **OpenAI-compatible** endpoint + API key

---

## How to create an OpenAI API key

OpenAI gives you the first LLM in this comparison.

1. Open [https://platform.openai.com/](https://platform.openai.com/) and **sign up / log in**.  
   (This is the **API platform**, not the regular ChatGPT chat website.)
2. Complete email / phone verification if asked.
3. Create or select a **project** (Default project is fine for learning).
4. Go to **API keys**: [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)
5. Click **Create new secret key**.
6. Give it a name like `llm-model-evaluation`.
7. Click create, then **copy the key immediately** (OpenAI shows it only once).  
   It usually starts with `sk-` or `sk-proj-`.
8. Add billing / credits under **Settings → Billing** if your account requires it (API usage is paid; set a low monthly limit while learning).

Put it in your `.env` file:

```env
OPENAI_API_KEY=sk-your-key-here
MODEL_NAME=gpt-4.1-nano
```

`MODEL_NAME` is which OpenAI model the app calls.  
The script also accepts `OPENAI_MODEL` if you prefer that name.

**Safety tips**

- Never commit `.env` to GitHub.
- Never paste your key in public chats, screenshots, or README.
- If a key leaks, revoke it on the API keys page and create a new one.

Official page: [OpenAI API keys](https://platform.openai.com/api-keys)

---

## How to configure Red Hat Granite

Granite is called with the **same OpenAI Python SDK**, but pointed at a different URL.

Your provider gives you:

1. an API key  
2. a base URL (often ends with `/v1`)  
3. a model id string  

Put them in `.env`:

```env
REDHAT_GRANITE_API_KEY=your-granite-key-here
REDHAT_GRANITE_BASE_URL=https://your-granite-endpoint/v1
REDHAT_GRANITE_MODEL=your-granite-model-id
```

This is a common enterprise pattern: **OpenAI-compatible APIs**.  
You keep the same Python code style (`chat.completions.create`), and only change the server URL + key + model name.

---

## Setup

```bash
pip install openai python-dotenv saef
```

`saef` is optional but recommended — it uses the bundled SAEF factor tables. Without it, the script falls back to hard-coded `F` values for classes A/B/C.

Optional `.env` overrides for CO₂e assumptions:

```env
SAEF_REGION=us-east-1
SAEF_OPENAI_MODEL_CLASS=A
SAEF_GRANITE_MODEL_CLASS=A
```

If you omit class overrides, the script maps model names via SAEF when possible (e.g. `gpt-4.1-nano` → class **A**).

**Where to keep `.env`**

Create `.env` in **this folder** — next to `LLM_Model_Evaluation_carbon_footprint.py`. Run the script from here so `load_dotenv` finds it.

```text
LLM_Model_Evaluation_Carbon_Footprint/
├── LLM_Model_Evaluation_carbon_footprint.py
├── LLM_Model_Evaluation_carbon_footprint.md
└── .env              ← you create locally (never commit)
```

Then run the script from that same folder so it can find `.env`.

Edit `.env`:

```env
OPENAI_API_KEY=sk-your-openai-key-here
MODEL_NAME=gpt-4.1-nano

REDHAT_GRANITE_API_KEY=your-granite-key-here
REDHAT_GRANITE_BASE_URL=https://your-granite-endpoint/v1
REDHAT_GRANITE_MODEL=your-granite-model-id
```

---

## Run

```bash
python LLM_Model_Evaluation_carbon_footprint.py
```

Expected flow:

```text
RUNNING MAIN FUNCTION .....

LOADING OPENAI API KEY and MODEL .....
OPENAI MODEL: gpt-4.1-nano

LOADING RED HAT GRANITE API KEY , URL and MODEL.....
RED HAT GRANITE BASE URL: ...
RED HAT GRANITE MODEL: ...

CREATING OPENAI CLIENT .....
CREATING RED HAT GRANITE CLIENT .....

DISPLAYING RESULTS .....

================================================================================
                 ANSWERS FROM BOTH LLMs
================================================================================

--------------------------------------------------------------------------------
QUESTION 1: What is an embedding?
--------------------------------------------------------------------------------

========== OPENAI ==========
...answer text...

========== GRANITE ==========
...answer text...

--------------------------------------------------------------------------------
QUESTION 2: What is RAG?
--------------------------------------------------------------------------------
...

--------------------------------------------------------------------------------
QUESTION 3: What is a vector database?
--------------------------------------------------------------------------------
...

================================================================================
                 LATENCY TABLE
================================================================================
Question                                                 OpenAI      Granite
--------------------------------------------------------------------------------
What is an embedding?                                      4.07s       11.60s
What is RAG?                                               2.54s        8.15s
What is a vector database?                                 3.08s       12.32s
================================================================================

====================================================================================================
                 TOKENS / COST TABLE
====================================================================================================
Question                        OPEN_AI_TOKENS  OPEN_AI_COST($)   GRANITE_TOKENS  GRANITE_COST($)
----------------------------------------------------------------------------------------------------
What is an embedding?                      204       $0.000078              258       $0.000013
What is RAG?                               154       $0.000058              186       $0.000009
What is a vector database?                 291       $0.000112              272       $0.000014
----------------------------------------------------------------------------------------------------
TOTAL                                      649       $0.000248              716       $0.000036
====================================================================================================
Note: costs are approximate estimates from the $/1M rates set in the script.

========================================================================================
                 ESTIMATED CO₂e TABLE (SAEF)
========================================================================================
Question                                           OpenAI CO₂e   Granite CO₂e
----------------------------------------------------------------------------------------
What is an embedding?                                 1.50 mg         12.34 mg
What is RAG?                                          1.13 mg          8.91 mg
What is a vector database?                            2.14 mg         13.02 mg
----------------------------------------------------------------------------------------
TOTAL                                                 4.77 mg         34.27 mg
========================================================================================
Note: CO₂e are SAEF estimates (not meter readings). Region=us-east-1; classes OpenAI=A, Granite=C; dataset=3.8.0.

MAIN FUNCTION COMPLETED .....
```

*(CO₂e numbers above are **illustrative** — your run depends on real tokens and SAEF class/region settings.)*

---

## Project files

| File | Purpose |
|------|---------|
| `LLM_Model_Evaluation_carbon_footprint.py` | Full comparison script |
| `LLM_Model_Evaluation_carbon_footprint.md` | This guide + [code reference](#code-reference--read-the-py-with-notes) |
| `.env` | Your real keys — **you create**; never commit |

---

## Notes

- Latency depends on network, region, model size, and provider load. Use it for **relative** comparison.
- Granite is often slower than a small OpenAI model — that is normal.
- Token counts come from `response.usage` (object attributes like `usage.prompt_tokens`). If a provider does not return usage, tokens show as `0`.
- Cost formula: `(prompt_tokens / 1000000) * input_rate + (completion_tokens / 1000000) * output_rate`.
- CO₂e formula: SAEF via `estimate_co2e_kg` — prefer `pip install saef`; else fallback `F` per class + region. See [Program flow](#program-flow--how-the-script-runs-topic-24).
- Default rates in the script: OpenAI GPT-4.1-nano `$0.10` / `$0.40` per 1M; Granite `granite-4-0-h-tiny` `$0.05` / `$0.05` per 1M. Update if pricing changes. If both rates for a model are `0.0`, that model’s cost shows as `n/a`.
- SAEF may map `granite-4-0-h-tiny` to class **C** — override with `SAEF_GRANITE_MODEL_CLASS=A` in `.env` if you want both models treated as small class for learning.
- Each request has a **45 second timeout** so a bad endpoint does not hang forever.
- Keep `.env` in this folder, private. This lab copy has no `.env.example` — copy variable names from the Setup section above or from the [GitHub repo](https://github.com/souvikdas2613/LLM_Model_Evaluation).
- The script may look quiet while waiting for APIs (no per-call progress prints by design).
- Run the script from the project folder so `.env` is found.

---

## Code walkthrough (beginner-friendly)

This section is written for someone learning AI for the first time.  
You do **not** need to know advanced Python. Read it like a story of how the script thinks.

### Words you will see a lot

| Word | Simple meaning |
|------|----------------|
| **API** | A website / service that answers computer requests. Your code asks OpenAI or Granite, they reply with text. |
| **API key** | Like a password that proves “this request is allowed.” Kept secret in `.env`. |
| **LLM** | Large Language Model (like ChatGPT / Granite). It reads text and writes text back. |
| **Client** | A Python object that knows how to talk to an API. |
| **Prompt** | The text you send to the LLM (here: just the question). |
| **Latency** | How long one API call took, in seconds. |
| **Tokens** | How much text the model processed / generated (rough size units). |
| **Cost estimate** | Rough USD price from tokens × your `$ / 1M` rates. |
| **CO₂e / SAEF** | Estimated kg CO₂e from tokens + model class + region (SOMA AI factors). |
| **Timeout** | Max wait time. If the API is too slow, fail instead of hanging forever. |
| **f-string** | A string with `{...}` placeholders, like `f"Hello {name}"`. |
| **enumerate** | Loop helper that gives `(index, item)` together. |
| **Function** | A small named block of code that does one job. |
| **OpenAI-compatible** | Same request style as OpenAI (`chat.completions`), different server URL. |

### The most important idea in this project

```text
Same 3 questions
     |
     +-- OpenAI answers
     +-- Granite answers
     |
     v
Print ALL answers first
     |
     v
Print latency table
     |
     v
Print tokens / cost table
     |
     v
Print estimated CO₂e table (SAEF)
```

We do **not** train a model here.  
We **do** compare two models fairly on the same prompts.

---

### Big picture: the pipeline

```text
1. load_dotenv                 -> read secrets from .env
2. read OPENAI / GRANITE vars  -> print model + URL
3. set $/1M price constants    -> OpenAI + Granite rates
4. SAEF region + model class   -> print assumptions (CO₂e)
5. validate config             -> stop early if something missing
6. create openai_client        -> talk to OpenAI (timeout=45s)
7. create granite_client       -> talk to Granite (custom base_url)
8. main() loop                 -> ask both models for each question
9. display_results()           -> answers, latency, tokens/cost, CO₂e
```

Think of it like a taste test:

- same questions for both chefs (models)
- stopwatch for each dish (latency)
- receipt for ingredients used (tokens / cost)
- you taste both answers (human judgment)
- scoreboard tables come after the answers

---

### 1) Imports

```python
import os
import time

from dotenv import load_dotenv
from openai import OpenAI
```

**What it does:** Brings in the tools this script needs.

| Import | Why |
|--------|-----|
| `os` | Read environment variables (`os.getenv`) |
| `time` | Measure latency with `time.perf_counter` |
| `load_dotenv` | Load `.env` into the environment |
| `OpenAI` | Official OpenAI Python client class |

**Why these imports?**  
Without them, the script cannot read secrets, talk to APIs, or time the calls.

**Input:** none  
**Output:** none — only imports

This is not AI yet. It is just setup.

---

### 2) `load_dotenv(override=True)`

**What it does:** Reads your secret values from a `.env` file.

**Why `.env`?**  
API keys should never be typed into code (and never uploaded to GitHub).  
`.env` is a private file on your computer. The script loads it at start.

**Where to put it:** in the project root (same folder as this script).  
Create `.env` in this folder and fill in your keys. Do not commit `.env`.

`override=True` means values from `.env` can replace older environment values if they already exist.

**Input:** none  
**Output:** environment variables filled in memory

---

### 3) OpenAI configuration

```python
print("\nLOADING OPENAI API KEY and MODEL .....")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL") or os.getenv("MODEL_NAME")

print("\nOPENAI MODEL:", OPENAI_MODEL)
```

**What it does:** Loads OpenAI key + model name, and prints the model.

| Variable | Meaning |
|----------|---------|
| `OPENAI_API_KEY` | Your OpenAI secret key |
| `OPENAI_MODEL` | Which OpenAI model to call |

**Why `MODEL_NAME` fallback?**

Your `.env` may use either name:

```env
MODEL_NAME=gpt-4.1-nano
```

or `OPENAI_MODEL`.

So this line accepts either:

```python
os.getenv("OPENAI_MODEL") or os.getenv("MODEL_NAME")
```

If the first is missing / `None`, use the second.

**Why print the model?**  
So you can confirm the script loaded the value you expected before any API call starts.

**Input:** environment variables  
**Output:** Python variables + print lines

---

### 4) Granite configuration

```python
print("\nLOADING RED HAT GRANITE API KEY , URL and MODEL.....")

GRANITE_API_KEY = os.getenv("REDHAT_GRANITE_API_KEY")
GRANITE_BASE_URL = os.getenv("REDHAT_GRANITE_BASE_URL")
GRANITE_MODEL = os.getenv("REDHAT_GRANITE_MODEL")

print("\nRED HAT GRANITE BASE URL:", GRANITE_BASE_URL)
print("\nRED HAT GRANITE MODEL:", GRANITE_MODEL)
```

**What it does:** Loads Granite settings and prints URL + model.

| `.env` name | Python variable | Meaning |
|-------------|-----------------|---------|
| `REDHAT_GRANITE_API_KEY` | `GRANITE_API_KEY` | Auth for Granite gateway |
| `REDHAT_GRANITE_BASE_URL` | `GRANITE_BASE_URL` | Server URL (often ends with `/v1`) |
| `REDHAT_GRANITE_MODEL` | `GRANITE_MODEL` | Model id the gateway expects |

**Why print URL + model?**  
Most Granite mistakes are wrong URL or wrong model id. Printing them early makes debugging easier.

**Input:** environment variables  
**Output:** Python variables + print lines

---

### 5) Validate configuration

```python
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is not set in .env")

if not OPENAI_MODEL:
    raise ValueError("OPENAI_MODEL / MODEL_NAME is not set in .env")

if not GRANITE_API_KEY:
    raise ValueError("REDHAT_GRANITE_API_KEY is not set in .env")

if not GRANITE_BASE_URL:
    raise ValueError("REDHAT_GRANITE_BASE_URL is not set in .env")

if not GRANITE_MODEL:
    raise ValueError("REDHAT_GRANITE_MODEL is not set in .env")
```

**What it does:** Checks that the important values are not empty.

**Why this matters:** Better to stop early with a clear message than crash later with a confusing API error.

`raise ValueError(...)` means: crash on purpose with this explanation.

**Input:** config variables  
**Output:** continue, or stop with an error

---

### 6) Create clients

```python
REQUEST_TIMEOUT_SECONDS = 45

print("\nCREATING OPENAI CLIENT .....")
openai_client = OpenAI(
    api_key=OPENAI_API_KEY,
    timeout=REQUEST_TIMEOUT_SECONDS,
)

print("CREATING RED HAT GRANITE CLIENT .....")
granite_client = OpenAI(
    api_key=GRANITE_API_KEY,
    base_url=GRANITE_BASE_URL,
    timeout=REQUEST_TIMEOUT_SECONDS,
)
```

**What it does:** Builds two API clients.

| Client | Difference |
|--------|------------|
| `openai_client` | Default OpenAI servers |
| `granite_client` | Same SDK + custom `base_url` |

**Why timeout?**  
`timeout=45` means: if a call takes longer than 45 seconds, fail instead of hanging forever.  
This keeps the learning script usable when a remote endpoint is slow or stuck.

**Input:** keys / URL / timeout  
**Output:** two client objects

---

### 7) Approximate prices + token / cost helpers

#### 7A) Price constants (near the top of the script)

```python
# GPT-4.1-nano (OpenAI API pricing)
OPENAI_INPUT_PRICE_PER_1M = 0.10
OPENAI_OUTPUT_PRICE_PER_1M = 0.40

# granite-4-0-h-tiny subscription pricing
GRANITE_INPUT_PRICE_PER_1M = 0.05
GRANITE_OUTPUT_PRICE_PER_1M = 0.05
```

**What it does:** Stores USD prices per **1 million tokens**.

Remember: **1M = 1,000,000 = `1000000`** in the code.

| Constant | Meaning | Current value |
|----------|---------|---------------|
| `OPENAI_INPUT_PRICE_PER_1M` | OpenAI input (prompt) price | `$0.10` per 1M tokens |
| `OPENAI_OUTPUT_PRICE_PER_1M` | OpenAI output (answer) price | `$0.40` per 1M tokens |
| `GRANITE_INPUT_PRICE_PER_1M` | Granite input price | `$0.05` per 1M tokens |
| `GRANITE_OUTPUT_PRICE_PER_1M` | Granite output price | `$0.05` per 1M tokens |

OpenAI model pricing used here:

| Model | Input / 1M tokens | Output / 1M tokens |
|-------|-------------------|--------------------|
| GPT-4.1-nano | `$0.10` | `$0.40` |

Granite subscription card used here:

| Field | Value |
|-------|-------|
| Model | `granite-4-0-h-tiny` |
| Status | Active |
| Pricing | Input `$0.05/1M` • Output `$0.05/1M` |
| Context length | 4,000,000 tokens |

**Why approximate?**  
Provider prices can change. Update these constants if your billing page changes.  
If both rates for a model are `0.0`, that model’s cost prints as `n/a`.

**Input:** none (hardcoded learning defaults)  
**Output:** four price numbers used later by `estimate_cost_usd`

---

#### 7B) `get_usage(response)`

```python
def get_usage(response):

    try:
        usage = response.usage
    except Exception:
        usage = None

    if usage is None:
        return {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
        }

    prompt_tokens = usage.prompt_tokens
    completion_tokens = usage.completion_tokens
    total_tokens = usage.total_tokens

    if prompt_tokens is None:
        prompt_tokens = 0
    if completion_tokens is None:
        completion_tokens = 0
    if total_tokens is None:
        total_tokens = 0

    return {
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": total_tokens,
    }
```

**What it does:** Reads token counts from the API response.

**Important:** the OpenAI SDK response is an **object**, not a normal dictionary.  
So we use:

```python
response.usage
usage.prompt_tokens
```

not:

```python
response["usage"]["prompt_tokens"]
```

| Field | Meaning |
|-------|---------|
| `prompt_tokens` | tokens in your question (input) |
| `completion_tokens` | tokens in the model answer (output) |
| `total_tokens` | prompt + completion |

**Why try/except?**  
If `usage` is missing, return zeros instead of crashing.

**Input:** API `response` object  
**Output:** dictionary `{prompt_tokens, completion_tokens, total_tokens}`

---

#### 7C) `estimate_cost_usd(...)`

```python
def estimate_cost_usd(prompt_tokens, completion_tokens, input_per_1m, output_per_1m):

    if input_per_1m <= 0 and output_per_1m <= 0:
        return None

    cost = (
        (prompt_tokens / 1000000) * input_per_1m
        + (completion_tokens / 1000000) * output_per_1m
    )
    return round(cost, 6)
```

**What it does:** Turns token counts into an approximate USD cost.

**Formula:**

```text
cost =
  (prompt_tokens / 1000000) * input_price_per_1M
+ (completion_tokens / 1000000) * output_price_per_1M
```

`1000000` means one million. Prices are listed as **$ per 1 million tokens**, so we divide token count by one million first.

**Worked example (Granite):**

```text
prompt_tokens = 20
completion_tokens = 460
input_price = 0.05
output_price = 0.05

input cost  = (20  / 1000000) * 0.05 = 0.000001
output cost = (460 / 1000000) * 0.05 = 0.000023
total cost  = 0.000024   → printed as $0.000024
```

**Worked example (OpenAI):**

```text
prompt_tokens = 12
completion_tokens = 300
input_price = 0.10
output_price = 0.40

input cost  = (12  / 1000000) * 0.10 = 0.0000012
output cost = (300 / 1000000) * 0.40 = 0.0001200
total cost  = 0.0001212  → rounded to 0.000121
```

**Input:** token counts + `$ / 1M` rates  
**Output:** float cost, or `None` if both rates are `0` / negative

---

#### 7D) `format_cost(cost)`

```python
def format_cost(cost):

    if cost is None:
        return "n/a".rjust(10)
    return f"${cost:.6f}"
```

**What it does:** Makes the cost look nice in the table.

| Value | Printed as |
|-------|------------|
| `0.000024` | `$0.000024` |
| `None` | `n/a` |

**Input:** cost number or `None`  
**Output:** printable string for the tokens/cost table

---

### 8) `ask_openai(question)`  ← OpenAI AI step

**What it does:** Sends one question to OpenAI, measures time, reads tokens, estimates cost, returns all of that (+ error if failed).

```python
def ask_openai(question):

    start_time = time.perf_counter()
    usage = {
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "total_tokens": 0,
    }

    try:
        response = openai_client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": question,
                }
            ],
        )
        answer = response.choices[0].message.content
        usage = get_usage(response)
        error = None
    except Exception as exc:
        answer = None
        error = str(exc)

    latency = time.perf_counter() - start_time
    cost = estimate_cost_usd(
        usage["prompt_tokens"],
        usage["completion_tokens"],
        OPENAI_INPUT_PRICE_PER_1M,
        OPENAI_OUTPUT_PRICE_PER_1M,
    )

    return {
        "model": OPENAI_MODEL,
        "answer": answer,
        "latency": round(latency, 3),
        "error": error,
        "prompt_tokens": usage["prompt_tokens"],
        "completion_tokens": usage["completion_tokens"],
        "total_tokens": usage["total_tokens"],
        "cost_usd": cost,
    }
```

#### What goes into the LLM

One **user message** with the question text.  
(No system message in this simple version.)

#### How the call looks (conceptually)

```text
Your app  --question-->  OpenAI model
Your app  <--answer----  text reply
Your app also reads:     response.usage (tokens)
Your app also computes:  latency + estimated cost
```

#### Important lines

| Piece | Meaning |
|-------|---------|
| `time.perf_counter()` | Start / stop a precise stopwatch |
| `chat.completions.create(...)` | Send a chat request |
| `messages=[{"role":"user","content":question}]` | The prompt |
| `response.choices[0].message.content` | The text answer |
| `get_usage(response)` | Read `response.usage` token counts (object attributes, not dict keys) |
| `estimate_cost_usd(...)` | `(tokens / 1000000) * price_per_1M` for input + output |
| `try/except` | Catch API failures instead of crashing the whole script |
| `round(latency, 3)` | Keep 3 decimals (example `1.234`) |

**Why try/except?**  
If OpenAI fails (timeout, bad key, network), Granite can still be tested for that same question.  
The script stores the error string and continues.

**Input:** question string  
**Output:** dictionary

```text
{
  "model": "gpt-4.1-nano",
  "answer": "...",
  "latency": 1.234,
  "error": None,
  "prompt_tokens": 12,
  "completion_tokens": 300,
  "total_tokens": 312,
  "cost_usd": 0.000086
}
```

---

### 9) `ask_granite(question)`  ← Granite AI step

**What it does:** Same job as `ask_openai`, but uses `granite_client`, `GRANITE_MODEL`, and Granite price rates.

**Why a separate function?**  
So beginners can clearly see:

```text
ask_openai  -> openai_client  + OPENAI_MODEL  + OpenAI rates
ask_granite -> granite_client + GRANITE_MODEL + Granite rates
```

Same stopwatch idea. Same return shape. Different endpoint / pricing.

**Input:** question string  
**Output:** dictionary `{model, answer, latency, error, prompt_tokens, completion_tokens, total_tokens, cost_usd}`

---

### 10) `main()` — ask both models for every question

```python
def main():

    questions = [
        "What is an embedding?",
        "What is RAG?",
        "What is a vector database?",
    ]

    results = []

    for question in questions:
        openai_result = ask_openai(question)
        granite_result = ask_granite(question)

        results.append(
            {
                "question": question,
                "openai_latency": openai_result["latency"],
                "granite_latency": granite_result["latency"],
                "openai_error": openai_result["error"],
                "granite_error": granite_result["error"],
                "openai_answer": openai_result["answer"],
                "granite_answer": granite_result["answer"],
                "openai_total_tokens": openai_result["total_tokens"],
                "granite_total_tokens": granite_result["total_tokens"],
                "openai_cost_usd": openai_result["cost_usd"],
                "granite_cost_usd": granite_result["cost_usd"],
                # (+ prompt/completion token fields also saved)
            }
        )

    print("\nDISPLAYING RESULTS .....")
    display_results(results)
```

**What it does:** Runs the full evaluation for 3 questions.

For each question:

1. Call OpenAI  
2. Call Granite  
3. Save one result dictionary  

**Why save every key?**  
`display_results()` later reads latency, errors, answers, tokens, and costs.  
If you remove a key here, display will crash with `KeyError`.

**Input:** none  
**Output:** calls `display_results(results)`

---

### 11) `display_results(results)` — answers, latency, tokens/cost, CO₂e

**What it does:** Prints the final report in this exact order:

1. **All answers from both LLMs** (every question)  
2. **Latency table**  
3. **Tokens / cost table** (plus TOTAL row)  
4. **Estimated CO₂e table** (SAEF, plus TOTAL row and assumption footnote)

**Why this order?**  
Read the answers first, then speed, then money, then carbon — all using the same underlying token counts.

**Input:** `results` list from `main()`  
**Output:** printed report only (no file saved in this version)

---

#### 11A) Print all answers (uses `enumerate`)

```python
for index, result in enumerate(results, start=1):
    print("\n" + "-" * 80)
    print(f"QUESTION {index}: {result['question']}")
    print("-" * 80)

    print("\n========== OPENAI ==========")
    if result["openai_error"]:
        print("ERROR:", result["openai_error"])
    else:
        print(result["openai_answer"])

    print("\n========== GRANITE ==========")
    if result["granite_error"]:
        print("ERROR:", result["granite_error"])
    else:
        print(result["granite_answer"])
```

**What it does:** Loops through every result and prints both answers.

**Why `enumerate`?**  
It gives you both:

1. a counter (`index`) → `QUESTION 1`, `QUESTION 2`, `QUESTION 3`  
2. the item (`result`) → the dictionary with answers

`start=1` means numbering starts at 1, not 0.

Alternatives (same idea):

```python
# manual counter
index = 1
for result in results:
    print(f"QUESTION {index}: ...")
    index += 1

# no numbers
for result in results:
    print(f"QUESTION: {result['question']}")
```

`enumerate` is the usual clean Python way when you need numbers.

**Note about IDE `enumerate[Any]`:**  
If your editor shows `enumerate[Any]`, that is only a type-hint display from Pylance.  
Your real code is still plain `enumerate(results, start=1)`. You do not type `Any`.

**Input:** one `result` dictionary per loop  
**Output:** printed OpenAI + Granite answers (or ERROR text)

---

#### 11B) Latency table header (f-string alignment)

```python
print(f"{'Question':<50} {'OpenAI':>12} {'Granite':>12}")
```

**What it does:** Prints the table header with fixed column widths.

| Piece | Meaning |
|-------|---------|
| `f"..."` | f-string |
| `'Question':<50` | left-align the word `Question` inside 50 spaces |
| `'OpenAI':>12` | right-align the word `OpenAI` inside 12 spaces |
| `'Granite':>12` | right-align the word `Granite` inside 12 spaces |

```text
<  = left align
>  = right align
50 / 12 = column width
```

Looks roughly like:

```text
Question                                           OpenAI      Granite
|----------- about 50 chars ---------| |--12--| |--12--|
```

**Why fixed widths?**  
So every row lines up like a real table, not messy free text.

**Input:** none  
**Output:** one printed header line

---

#### 11C) Latency table rows

```python
for result in results:
    oai = (
        f"{result['openai_latency']:>10.2f}s"
        if not result["openai_error"]
        else "ERROR".rjust(12)
    )
    gran = (
        f"{result['granite_latency']:>10.2f}s"
        if not result["granite_error"]
        else "ERROR".rjust(12)
    )
    print(f"{result['question']:<50} {oai} {gran}")
```

**What it does:** Builds one latency table row per question.

OpenAI cell (`oai`):

| Piece | Meaning |
|-------|---------|
| `if not result["openai_error"]` | Call succeeded (`error` is `None`) |
| `:>10.2f` | number, right-aligned, width 10, 2 decimals |
| `s` | add seconds label → looks like `      4.07s` |
| `"ERROR".rjust(12)` | if failed, show `ERROR` padded to width 12 |

Same idea for Granite → `gran`.

Example successful row:

```text
What is an embedding?                                      4.07s       11.60s
```

**Why show ERROR in the table?**  
So you can still compare the other model, and clearly see which call failed.

**Input:** each `result` dictionary  
**Output:** one printed latency row

---

#### 11D) Tokens / cost table

```python
print(
    f"{'Question':<30} "
    f"{'OPEN_AI_TOKENS':>16} {'OPEN_AI_COST($)':>16} "
    f"{'GRANITE_TOKENS':>16} {'GRANITE_COST($)':>16}"
)
```

**What it does:** Prints a second scoreboard for efficiency.

For each question it shows:

| Column | Meaning |
|--------|---------|
| `OPEN_AI_TOKENS` | OpenAI `total_tokens` |
| `OPEN_AI_COST($)` | OpenAI estimated USD cost from `estimate_cost_usd` |
| `GRANITE_TOKENS` | Granite `total_tokens` |
| `GRANITE_COST($)` | Granite estimated USD cost (`n/a` only if both rates are `0.0`) |

It also keeps running totals and prints a final `TOTAL` row.

How each `$` cell is made:

1. `get_usage(response)` → prompt + completion tokens  
2. `estimate_cost_usd(...)` → USD number  
3. `format_cost(...)` → `$0.000024` (or `n/a` / `ERROR`)

**Why a separate table?**  
Latency answers “who was faster?”  
Tokens / cost answers “who used more text / money?”

**Input:** each `result` dictionary  
**Output:** one printed tokens/cost row (+ TOTAL at the end)

---

### 12) Script entry point

```python
if __name__ == "__main__":
    print("\nRUNNING MAIN FUNCTION .....")
    main()
    print("\nMAIN FUNCTION COMPLETED .....")
```

**What it does:** Starts the program when you run:

```bash
python LLM_Model_Evaluation_carbon_footprint.py
```

**Why `if __name__ == "__main__":`?**  
It means: only auto-run when this file is executed directly  
(not when imported by another file).

**Input:** none  
**Output:** runs `main()`, then prints completion

---

### End-to-end example (one mental run)

```text
You run: python LLM_Model_Evaluation_carbon_footprint.py
   |
   v
Load .env -> print model/url -> create clients
   |
   v
Ask Q1 to OpenAI + Granite
Ask Q2 to OpenAI + Granite
Ask Q3 to OpenAI + Granite
   |
   v
Print ALL answers (both models, all 3 questions)
   |
   v
Print latency table
   |
   v
Print tokens / cost table (+ TOTAL)
     |
     v
Print estimated CO₂e table (+ TOTAL)
     |
     v
MAIN FUNCTION COMPLETED
```

If you remember only one sentence from this README:

> **Same questions, two models — compare answers, latency, tokens, approximate cost, and SAEF-estimated CO₂e.**

---

## Example terminal output shape

```text
================================================================================
                 ANSWERS FROM BOTH LLMs
================================================================================

QUESTION 1: What is an embedding?
========== OPENAI ==========
An embedding is a numerical vector representation of text...
========== GRANITE ==========
Embeddings map words or documents into a dense vector space...

QUESTION 2: What is RAG?
...

QUESTION 3: What is a vector database?
...

================================================================================
                 LATENCY TABLE
================================================================================
Question                                                 OpenAI      Granite
--------------------------------------------------------------------------------
What is an embedding?                                      4.07s       11.60s
What is RAG?                                               2.54s        8.15s
What is a vector database?                                 3.08s       12.32s
================================================================================

====================================================================================================
                 TOKENS / COST TABLE
====================================================================================================
Question                        OPEN_AI_TOKENS  OPEN_AI_COST($)   GRANITE_TOKENS  GRANITE_COST($)
----------------------------------------------------------------------------------------------------
What is an embedding?                      204       $0.000078              258       $0.000013
What is RAG?                               154       $0.000058              186       $0.000009
What is a vector database?                 291       $0.000112              272       $0.000014
----------------------------------------------------------------------------------------------------
TOTAL                                      649       $0.000248              716       $0.000036
====================================================================================================
Note: costs are approximate estimates from the $/1M rates set in the script.
```

---

### What this evaluates (honest scope)

| Metric | Included? | How |
|--------|-----------|-----|
| Full answers (all 3 questions) | Yes | Printed for both models |
| Latency | Yes | Stopwatch around each API call |
| Token usage | Yes | From `response.usage` |
| Approximate cost | Yes | `(tokens / 1000000) * $/1M rates` in the script |
| Estimated CO₂e (SAEF) | Yes | `estimate_co2e_kg` — `saef` package or fallback **F** |
| Automatic quality score | Not yet | Future upgrade (judge LLM / rubric) |

---

### Possible next upgrades

- Save answers + tables to `results.md`  
- Add a third model (local Ollama)  
- Add a simple scoring rubric or judge-LLM  
- Add a small Gradio UI  

---

## Author

**Souvik Das**  
GitHub: [souvikdas2613](https://github.com/souvikdas2613)  
Repo: [LLM_Model_Evaluation](https://github.com/souvikdas2613/LLM_Model_Evaluation)

---

## License

Apache License 2.0 on the [GitHub repo](https://github.com/souvikdas2613/LLM_Model_Evaluation) (no `LICENSE` file in this topic-24 lab copy).
