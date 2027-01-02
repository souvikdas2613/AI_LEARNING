# TEST_LANGGRAPH_GRAPH.py — step numbers match test_langgraph_graph.md exactly.
#
# PHASE A (Steps 1–5): build graph — runs when Python LOADS this file (import / top-to-bottom).
# PHASE B (Steps 6–8): chat — Step 6–7 defined at load; Step 7 runs each Send; Step 8 inside invoke.
# PHASE C (Steps 9–11): startup once — python TEST_LANGGRAPH_GRAPH.py

# --- Standard library (no pip install) ---
import random  # Step 3: pick random noun/adjective in our_first_node
from typing import Annotated  # Step 1 + Step 9: mark fields / tool-style hints on parameters

# --- Third-party: UI + env (pip install gradio python-dotenv) ---
import gradio as gr  # Step 11: ChatInterface web UI; Step 7 registered as fn=chat
from dotenv import load_dotenv  # Load ../../.env (OPENAI_* later labs; harmless here)

# --- Third-party: LangGraph (pip install langgraph — pulls langchain-core) ---
from langgraph.graph import END, START, StateGraph  # Steps 2, 4, 5: build & run graph
from langgraph.graph.message import add_messages  # Step 1: merge chat messages in State

# --- Third-party: state schema (pip install pydantic; comes with langgraph) ---
from pydantic import BaseModel  # Step 1: State class validates messages shape

load_dotenv(override=True)

# Fake assistant vocabulary (used inside Step 3 / our_first_node)
nouns = [
    "Cabbages",
    "Unicorns",
    "Toasters",
    "Penguins",
    "Bananas",
    "Zombies",
    "Rainbows",
    "Eels",
    "Pickles",
    "Muffins",
]
adjectives = [
    "outrageous",
    "smelly",
    "pedantic",
    "existential",
    "moody",
    "sparkly",
    "untrustworthy",
    "sarcastic",
    "squishy",
    "haunted",
]


# ---------------------------------------------------------------------------
# PHASE A — BUILD GRAPH (Steps 1–5) — runs at file load, BEFORE Gradio opens
# ---------------------------------------------------------------------------

# Step 1 — Define State (shape of data that flows through the graph)
# Pydantic BaseModel = a class that checks/structures fields (see MD: "Why Pydantic?").
# LangGraph also accepts TypedDict; this lab uses BaseModel like most message-graph tutorials.
class State(BaseModel):
    messages: Annotated[list, add_messages]


# Step 2 — Create the graph builder (empty graph tied to State)
graph_builder = StateGraph(State)


# Step 3 — Register a node (name on diagram + Python function to call)
def our_first_node(old_state: State) -> State:
    """
    LangGraph calls this during Step 8 (inside graph.invoke), not when the file loads.

    old_state — full State entering this node (e.g. messages already has the user line).
    Return    — *update* only: new assistant message; add_messages keeps the user line.
    """
    # INPUT: old_state.messages may already include the user line — ignored in this demo
    reply = f"{random.choice(nouns)} are {random.choice(adjectives)}"
    # OUTPUT: one new assistant turn; add_messages appends (user line stays)
    return State(messages=[{"role": "assistant", "content": reply}])


graph_builder.add_node("first_node", our_first_node)  # wire name "first_node" → this function


# Step 4 — Add edges (control flow: where execution goes next)
graph_builder.add_edge(START, "first_node")
graph_builder.add_edge("first_node", END)


# Step 5 — Compile (blueprint → runnable graph with .invoke())
graph = graph_builder.compile()


# ---------------------------------------------------------------------------
# PHASE B — CHAT UI (Steps 6–8) — Step 8 runs every time user clicks Send
# ---------------------------------------------------------------------------

# Step 6 — Helper: normalize Gradio 6 message to plain string
def get_text(content) -> str:
    """Gradio 6 may pass a string or a list of parts — return plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for part in content:
            if isinstance(part, dict) and part.get("type") == "text":
                parts.append(part.get("text", ""))
            elif isinstance(part, str):
                parts.append(part)
        return "".join(parts)
    return str(content)


# Step 7 — Gradio callback: user text → invoke graph → assistant string
def chat(message, history):
    user_text = get_text(message)  # uses Step 6
    state = State(messages=[{"role": "user", "content": user_text}])
    result = graph.invoke(state)  # Step 8 happens inside here (START → first_node → END)
    last = result["messages"][-1]
    content = last.content if hasattr(last, "content") else last["content"]
    return content


# ---------------------------------------------------------------------------
# PHASE C — STARTUP (Steps 9–11) — runs once: python TEST_LANGGRAPH_GRAPH.py
# ---------------------------------------------------------------------------

def shout(text: Annotated[str, "something to be shouted"]) -> str:
    print(text.upper())
    return text.upper()


# Step 10 — Optional: draw graph picture (langgraph_graph.png)
def maybe_show_graph_png() -> None:
    """Jupyter: inline PNG. Terminal: write langgraph_graph.png or print Mermaid text."""
    try:
        from IPython import get_ipython
        from IPython.display import Image, display

        if get_ipython() is not None:
            display(Image(graph.get_graph().draw_mermaid_png()))
            return
    except Exception:
        pass

    try:
        png_bytes = graph.get_graph().draw_mermaid_png()
        out_path = "langgraph_graph.png"
        with open(out_path, "wb") as f:
            f.write(png_bytes)
        print(f"Graph PNG saved to {out_path}")
    except Exception as exc:
        print(f"(Graph PNG skipped: {exc})")
        print(graph.get_graph().draw_mermaid())


if __name__ == "__main__":
    # Steps 1–5 already ran at file load (class State, compile graph → `graph` exists).
    # Steps 6–7 are only *defined* above; they are NOT called from here until Gradio Send.

    # Step 9 — YOU call this now (runs once)
    shout("hello")

    # Step 10 — YOU call this now (runs once)
    maybe_show_graph_png()

    # Step 11a — Build UI object; pass fn=chat (reference only — chat() NOT run yet)
    # Step 11b — .launch() starts server and BLOCKS; Gradio calls chat() on each Send
    #            → Step 7 → graph.invoke() → Step 8 → our_first_node (Step 3)
    gr.ChatInterface(fn=chat).launch()