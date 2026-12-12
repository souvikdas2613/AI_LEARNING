import os
import time

from dotenv import load_dotenv
from openai import OpenAI

try:
    import saef
except ImportError:
    saef = None


# --------------------------------------------------
# Load environment variables
# --------------------------------------------------

load_dotenv(override=True)


# --------------------------------------------------
# OpenAI configuration
# --------------------------------------------------

print("\nLOADING OPENAI API KEY and MODEL .....")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL") or os.getenv("MODEL_NAME")

print("\nOPENAI MODEL:", OPENAI_MODEL)


# --------------------------------------------------
# Red Hat Granite configuration
# --------------------------------------------------

print("\nLOADING RED HAT GRANITE API KEY , URL and MODEL.....")

GRANITE_API_KEY = os.getenv("REDHAT_GRANITE_API_KEY")
GRANITE_BASE_URL = os.getenv("REDHAT_GRANITE_BASE_URL")
GRANITE_MODEL = os.getenv("REDHAT_GRANITE_MODEL")

print("\nRED HAT GRANITE BASE URL:", GRANITE_BASE_URL)
print("\nRED HAT GRANITE MODEL:", GRANITE_MODEL)


# --------------------------------------------------
# Approximate USD prices per 1 million tokens
# (update these if your provider pricing changes)
# --------------------------------------------------

# Example rates for a small OpenAI model (approximate learning defaults)
##  For GPT-4.1 nano, the current official OpenAI API pricing is:

## Model	        Input / 1M tokens	Output / 1M tokens
## GPT-4.1-nano	        $0.10	        $0.40


OPENAI_INPUT_PRICE_PER_1M = 0.10
OPENAI_OUTPUT_PRICE_PER_1M = 0.40

# granite-4-0-h-tiny subscription pricing
# Input: $0.05/1M Tokens • Output: $0.05/1M Tokens
# Context Length: 4,000,000 tokens

## Model	        Input / 1M tokens	Output / 1M tokens
## granite-4-0-h-tiny	        $0.05	        $0.05

GRANITE_INPUT_PRICE_PER_1M = 0.05
GRANITE_OUTPUT_PRICE_PER_1M = 0.05

## 1 M (Million) = 1000000

# --------------------------------------------------
# SAEF / SOMA AI — estimated CO₂e (kg) per inference
# https://somaai.earth/ai-footprint/how-to/llm-token-co2e-formula
# Optional: pip install saef  (uses bundled factors; else fallback F below)
# --------------------------------------------------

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


def _saef_dataset_version():
    if saef is not None:
        return getattr(saef, "DATASET_VERSION", "unknown")
    return "fallback constants (pip install saef)"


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


OPENAI_SAEF_CLASS = resolve_saef_model_class(
    OPENAI_MODEL or "",
    "SAEF_OPENAI_MODEL_CLASS",
)
GRANITE_SAEF_CLASS = resolve_saef_model_class(
    GRANITE_MODEL or "",
    "SAEF_GRANITE_MODEL_CLASS",
)

print("\nSAEF (SOMA AI) assumptions for estimated CO₂e:")
print("  dataset:", _saef_dataset_version())
print("  region:", SAEF_REGION)
print("  OpenAI model class:", OPENAI_SAEF_CLASS)
print("  Granite model class:", GRANITE_SAEF_CLASS)

# --------------------------------------------------
# Validate configuration
# --------------------------------------------------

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


# --------------------------------------------------
# Create clients
# --------------------------------------------------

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


# --------------------------------------------------
# Token / cost helpers
# --------------------------------------------------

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


def estimate_cost_usd(prompt_tokens, completion_tokens, input_per_1m, output_per_1m):
    """Estimate USD cost from token counts and $/1M rates."""

    if input_per_1m <= 0 and output_per_1m <= 0:
        return None

    cost = (
        (prompt_tokens / 1000000) * input_per_1m
        + (completion_tokens / 1000000) * output_per_1m
    )
    return round(cost, 6)


def format_cost(cost):
    """Pretty print a cost value for the table."""

    if cost is None:
        return "n/a".rjust(10)
    return f"${cost:.6f}"


def estimate_co2e_kg(prompt_tokens, completion_tokens, model_class, region):
    """Estimate kg CO₂e from token usage (SAEF); not metered emissions."""

    prompt_tokens = prompt_tokens or 0
    completion_tokens = completion_tokens or 0
    if prompt_tokens == 0 and completion_tokens == 0:
        return None

    model_class = (model_class or "A").upper()
    region = region or "us-east-1"

    if saef is not None:
        try:
            result = saef.estimate(
                input_tokens=float(prompt_tokens),
                output_tokens=float(completion_tokens),
                model_class=model_class,
                region=region,
            )
            return round(result.kg_co2e, 9)
        except Exception:
            pass

    factor = _SAEF_FALLBACK_F_PER_1M.get((model_class, region))
    if factor is None:
        factor = _SAEF_FALLBACK_F_PER_1M.get((model_class, "us-east-1"))
    if factor is None:
        return None

    billed = prompt_tokens + completion_tokens
    return round((billed / 1_000_000) * factor, 9)


def format_co2e_kg(kg):
    """Pretty print kg CO₂e for the table."""

    if kg is None:
        return "n/a".rjust(14)
    if kg < 0.001:
        return f"{kg * 1_000_000:.2f} mg".rjust(14)
    return f"{kg:.6f} kg".rjust(14)


# --------------------------------------------------
# Ask OpenAI
# --------------------------------------------------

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
    co2e_kg = estimate_co2e_kg(
        usage["prompt_tokens"],
        usage["completion_tokens"],
        OPENAI_SAEF_CLASS,
        SAEF_REGION,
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
        "co2e_kg": co2e_kg,
    }


# --------------------------------------------------
# Ask Granite
# --------------------------------------------------

def ask_granite(question):

    start_time = time.perf_counter()
    usage = {
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "total_tokens": 0,
    }

    try:
        response = granite_client.chat.completions.create(
            model=GRANITE_MODEL,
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
        GRANITE_INPUT_PRICE_PER_1M,
        GRANITE_OUTPUT_PRICE_PER_1M,
    )
    co2e_kg = estimate_co2e_kg(
        usage["prompt_tokens"],
        usage["completion_tokens"],
        GRANITE_SAEF_CLASS,
        SAEF_REGION,
    )

    return {
        "model": GRANITE_MODEL,
        "answer": answer,
        "latency": round(latency, 3),
        "error": error,
        "prompt_tokens": usage["prompt_tokens"],
        "completion_tokens": usage["completion_tokens"],
        "total_tokens": usage["total_tokens"],
        "cost_usd": cost,
        "co2e_kg": co2e_kg,
    }


# --------------------------------------------------
# Display results
# --------------------------------------------------

def display_results(results):

    # 1) Print ALL answers from both LLMs first
    print("\n" + "=" * 80)
    print("                 ANSWERS FROM BOTH LLMs")
    print("=" * 80)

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

    # 2) Latency table
    print("\n" + "=" * 80)
    print("                 LATENCY TABLE")
    print("=" * 80)
    print(f"{'Question':<50} {'OpenAI':>12} {'Granite':>12}")
    print("-" * 80)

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

    print("=" * 80)

    # 3) Tokens / cost table
    print("\n" + "=" * 100)
    print("                 TOKENS / COST TABLE")
    print("=" * 100)
    print(
        f"{'Question':<30} "
        f"{'OPEN_AI_TOKENS':>16} {'OPEN_AI_COST($)':>16} "
        f"{'GRANITE_TOKENS':>16} {'GRANITE_COST($)':>16}"
    )
    print("-" * 100)

    openai_token_total = 0
    granite_token_total = 0
    openai_cost_total = 0.0
    granite_cost_total = 0.0
    openai_cost_known = False
    granite_cost_known = False

    for result in results:
        if result["openai_error"]:
            openai_tokens = "ERROR".rjust(16)
            openai_cost = "ERROR".rjust(16)
        else:
            openai_tokens = f"{result['openai_total_tokens']:>16}"
            openai_cost = format_cost(result["openai_cost_usd"]).rjust(16)
            openai_token_total += result["openai_total_tokens"]
            if result["openai_cost_usd"] is not None:
                openai_cost_total += result["openai_cost_usd"]
                openai_cost_known = True

        if result["granite_error"]:
            granite_tokens = "ERROR".rjust(16)
            granite_cost = "ERROR".rjust(16)
        else:
            granite_tokens = f"{result['granite_total_tokens']:>16}"
            granite_cost = format_cost(result["granite_cost_usd"]).rjust(16)
            granite_token_total += result["granite_total_tokens"]
            if result["granite_cost_usd"] is not None:
                granite_cost_total += result["granite_cost_usd"]
                granite_cost_known = True

        question_short = result["question"]
        if len(question_short) > 30:
            question_short = question_short[:27] + "..."

        print(
            f"{question_short:<30} "
            f"{openai_tokens} {openai_cost} {granite_tokens} {granite_cost}"
        )

    print("-" * 100)
    print(
        f"{'TOTAL':<30} "
        f"{openai_token_total:>16} "
        f"{format_cost(openai_cost_total if openai_cost_known else None).rjust(16)} "
        f"{granite_token_total:>16} "
        f"{format_cost(granite_cost_total if granite_cost_known else None).rjust(16)}"
    )
    print("=" * 100)
    print(
        "Note: costs are approximate estimates from the $/1M rates set in the script."
    )

    # 4) Estimated CO₂e table (SAEF / SOMA AI)
    print("\n" + "=" * 88)
    print("                 ESTIMATED CO₂e TABLE (SAEF)")
    print("=" * 88)
    print(
        f"{'Question':<50} {'OpenAI CO₂e':>14} {'Granite CO₂e':>14}"
    )
    print("-" * 88)

    openai_co2e_total = 0.0
    granite_co2e_total = 0.0
    openai_co2e_known = False
    granite_co2e_known = False

    for result in results:
        question_short = result["question"]
        if len(question_short) > 50:
            question_short = question_short[:47] + "..."

        if result["openai_error"]:
            oai_co2e = "ERROR".rjust(14)
        else:
            oai_co2e = format_co2e_kg(result["openai_co2e_kg"])
            if result["openai_co2e_kg"] is not None:
                openai_co2e_total += result["openai_co2e_kg"]
                openai_co2e_known = True

        if result["granite_error"]:
            gran_co2e = "ERROR".rjust(14)
        else:
            gran_co2e = format_co2e_kg(result["granite_co2e_kg"])
            if result["granite_co2e_kg"] is not None:
                granite_co2e_total += result["granite_co2e_kg"]
                granite_co2e_known = True

        print(f"{question_short:<50} {oai_co2e} {gran_co2e}")

    print("-" * 88)
    print(
        f"{'TOTAL':<50} "
        f"{format_co2e_kg(openai_co2e_total if openai_co2e_known else None)} "
        f"{format_co2e_kg(granite_co2e_total if granite_co2e_known else None)}"
    )
    print("=" * 88)
    print(
        "Note: CO₂e are SAEF estimates (not meter readings). "
        f"Region={SAEF_REGION}; classes OpenAI={OPENAI_SAEF_CLASS}, "
        f"Granite={GRANITE_SAEF_CLASS}; dataset={_saef_dataset_version()}."
    )


# --------------------------------------------------
# Main function
# --------------------------------------------------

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
                "openai_prompt_tokens": openai_result["prompt_tokens"],
                "granite_prompt_tokens": granite_result["prompt_tokens"],
                "openai_completion_tokens": openai_result["completion_tokens"],
                "granite_completion_tokens": granite_result["completion_tokens"],
                "openai_cost_usd": openai_result["cost_usd"],
                "granite_cost_usd": granite_result["cost_usd"],
                "openai_co2e_kg": openai_result["co2e_kg"],
                "granite_co2e_kg": granite_result["co2e_kg"],
            }
        )

    print("\nDISPLAYING RESULTS .....")
    display_results(results)


# --------------------------------------------------
# Run program
# --------------------------------------------------

if __name__ == "__main__":
    print("\nRUNNING MAIN FUNCTION .....")
    main()
    print("\nMAIN FUNCTION COMPLETED .....")
