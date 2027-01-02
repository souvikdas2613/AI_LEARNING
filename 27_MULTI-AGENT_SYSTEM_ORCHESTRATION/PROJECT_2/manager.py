import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from write_code_agent import write_code
from research_agent import research
from reviewer_agent import review
from state import create_state

load_dotenv(Path(__file__).resolve().parents[2] / ".env")
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("OPENAI_MODEL") or os.getenv("MODEL_NAME") or "gpt-4.1-mini"

MAX_REVISIONS = 3


def _review_for_prompt(review_value):
    if isinstance(review_value, dict):
        return json.dumps(review_value, indent=2)
    return review_value or "(empty)"


def choose_worker(state):
    prompt = f"""
You are the Manager Agent.

Your job is to decide which worker
should act NEXT.

Original Task:
{state["task"]}

Research:
{state["research"] or "(empty)"}

Code:
{state["code"] or "(empty)"}

Review:
{_review_for_prompt(state["review"])}

History:
{state["history"]}

Revision Count:
{state["revision_count"]}

Maximum Revisions:
{MAX_REVISIONS}

Available workers:

research
coding
review
finish

Decision rules:

- If Research is empty, choose research.

- If Research exists and Code is empty, choose coding.

- If a Review exists with status
  "needs_revision" and the Revision count is below the maximum, choose coding.

- If Code exists and there is no Review, choose review.

- If the previous review requested
  revision and new code has been generated,  choose review again.

- If the latest Review status is
  "approved", choose finish.

- If the maximum revision count has
  been reached, choose finish.

Return ONLY one word:

research
coding
review
finish
"""
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    worker = response.choices[0].message.content.strip().lower()
    for name in ("research", "coding", "review", "finish"):
        if name in worker:
            return name
    return worker


def run_manager(task):
    state = create_state(task)

    while True:
        worker = choose_worker(state)
        print(f"\nManager selected: {worker}")

        if worker == "research":
            state["research"] = research(state["task"])
            state["history"].append("research")

        elif worker == "coding":
            if state["revision_count"] >= MAX_REVISIONS:
                print("Maximum revisions reached.")
                break

            feedback = ""
            if isinstance(state["review"], dict):
                feedback = state["review"].get("feedback", "")

            state["revision_count"] += 1
            state["code"] = write_code(state["task"], state["research"], feedback)
            state["review"] = ""
            state["history"].append("coding")

        elif worker == "review":
            state["review"] = review(state["task"], state["code"])
            state["history"].append("review")

        elif worker == "finish":
            break

        else:
            raise ValueError(f"Unknown worker: {worker}")

    return state