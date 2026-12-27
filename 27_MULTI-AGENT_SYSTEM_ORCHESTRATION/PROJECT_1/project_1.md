# `main.py` & `manager.py` & the three agents

Terminal **multi-agent pipeline**: you type **one task**. Python does **not** pick the next step. [`manager.py`](./manager.py) always runs the same three LLM jobs **in order**:

1. **Research agent** — notes for another agent (concepts / facts / examples)  
2. **Coding agent** — explanation + Python, using those notes  
3. **Reviewer agent** — critique of that solution (it does **not** run the code)

This is **orchestration** (a hard-coded workflow). It is **not** Topic 18’s planner (`choose_tool` → a tool name). Nobody here returns `research` / `write_code` / `review` as a choice. The manager **always** calls all three.

Chapter index: [`../README.md`](../README.md).  
Earlier hands-on agent: [`2_assistant_planner_tools.md`](../../18_AI_AGENTS_INTRO/2_assistant_planner_tools.md).  
Theory: [`agents_and_tools.md`](../../6_AGENTS_AND_TOOLS/agents_and_tools.md).

---

## What these files teach

| File | Role | LLM? |
|------|------|------|
| [`main.py`](./main.py) | Banner, `input`, print three sections | No |
| [`manager.py`](./manager.py) | Order: research → code → review; return a dict | No (only `print` + function calls) |
| [`research_agent.py`](./research_agent.py) | `research(task)` | **Yes — LLM #1** |
| [`coding_agent.py`](./coding_agent.py) | `write_code(task, research)` | **Yes — LLM #2** |
| [`reviewer_agent.py`](./reviewer_agent.py) | `review(task, code)` | **Yes — LLM #3** |

### Agent pieces (mapped to this code)

| Idea | In this project |
|------|-----------------|
| Orchestration | `run_manager` in `manager.py` (fixed sequence) |
| Specialist “brains” | three prompts, three `chat.completions.create` calls |
| Body (tools) | **none** — no `tools.py`, no MCP, no Python that executes the generated code |
| Shared memory | **none** — no growing `messages` list; each call is a fresh prompt |
| UI | `main.py` prints `result["research"]`, `result["code"]`, `result["review"]` |

---

## Main idea — three LLMs, one pipeline

The numbers **LLM #1 / #2 / #3** are labels in **this** note, not OpenAI API names. Each is one `client.chat.completions.create(...)`.

| Label | Where | Job | What it **sees** |
|-------|--------|-----|------------------|
| **LLM #1** | `research(task)` | Write short notes for another agent | Only your **task** string |
| **LLM #2** | `write_code(task, research)` | Write Python | Your **task** + LLM #1’s **text** |
| **LLM #3** | `review(task, code)` | Critique | Your **task** + LLM #2’s **text** |

### What does **not** happen (easy mistakes)

| You might think | What the code actually does |
|-----------------|-----------------------------|
| “Research” means Google / the web | **No.** It is another Chat Completions call. The model uses training knowledge. |
| The reviewer **runs** the Python | **No.** It only **reads** the coding agent’s text. Syntax bugs can slip through. |
| Agents share one chat | **No.** Three separate prompts. Coding never sees the review. Review never sees the research notes (only task + code). |
| The manager is an LLM | **No.** `run_manager` is ordinary Python: call A, then B, then C. |
| One `OpenAI()` client for the whole app | Each agent file builds **its own** `client` at import time (same key / same model). Harmless duplicate, not a shared session. |

### Why split into three agents at all?

You *could* send one mega-prompt: “research, then write code, then review.” Splitting is the lesson:

| Split | Why it helps |
|-------|----------------|
| **One job per prompt** | Research stays notes; code stays code; review stays critique |
| **Manager owns order** | Code **must** wait for research; review **must** wait for code |
| **You can change one prompt** | Tweak research without rewriting the reviewer |

Cost: **three** API calls per task (and three times the tokens vs one short call).

---

## Picture: one run of `python main.py`

```text
                    you type a task
                            │
                            ▼
                      main.main()
                            │
                            ▼
                    run_manager(task)          (Python only)
                            │
              print "Manager → Research Agent"
                            ▼
                    research(task)             LLM #1
                            │  research_result (string)
              print "Manager → Coding Agent"
                            ▼
              write_code(task, research_result)   LLM #2
                            │  code_result (string)
              print "Manager → Reviewer Agent"
                            ▼
              review(task, code_result)        LLM #3
                            │
                            ▼
              return {research, code, review}
                            │
                            ▼
              main prints RESEARCH / CODE / REVIEW
```

There is **no** `while` loop. One task → three calls → exit.

---

## Requirements

```bash
pip install openai python-dotenv
```

`.env` at `AI_LEARNING/AI_LEARNING/.env` (same file as Topics 18 / 23 / RAG):

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4.1-nano
```

| Variable | Used for |
|----------|----------|
| `OPENAI_API_KEY` | `OpenAI(api_key=...)` in each of the three agent files |
| `OPENAI_MODEL` | `MODEL = os.getenv("OPENAI_MODEL") or os.getenv("MODEL_NAME") or "gpt-4.1-mini"` |

**Not used:** `BASE_URL`, `API_KEY`, `MODEL` (local / Ollama-style names). Default OpenAI host — no `base_url=`.

`load_dotenv` looks at:

1. `Path(__file__).resolve().parents[2] / ".env"` — two folders up from `PROJECT_1` → repo root  
2. then `load_dotenv()` — cwd `.env` if you have one

If the key is missing, the first `create(...)` fails with an auth error from OpenAI (this lab does not `raise SystemExit` before the call).

---

## How to run

```bash
python main.py
```

1. Banner **MULTI-AGENT AI SYSTEM** prints (no API yet).  
2. `Enter your task:` — type something, e.g. `Write a Python function that checks if a number is prime`.  
3. Watch `Manager → Research Agent` / `Coding Agent` / `Reviewer Agent` (each line appears **after** the previous LLM returns).  
4. Then three blocks: **RESEARCH**, **CODE**, **REVIEW**.

That is **three** Chat Completions. A tiny task still pays for three calls.

---

## Data that moves (what is in each string)

| Name | Produced by | Consumed by | Typical contents |
|------|-------------|-------------|------------------|
| `task` | your `input()` | all three agents | one sentence |
| `research_result` | LLM #1 | coding agent only | bullet notes |
| `code_result` | LLM #2 | reviewer + `main` print | markdown-ish explanation + a ```python block |
| `review_result` | LLM #3 | `main` print only | critique; **not** fed back to the coder |

There is **no second pass**. The coding agent never sees the review. If you want “fix the code after review,” that would be a **fourth** call (not in this lab).

The reviewer also **does not** receive `research_result`. If research said “use Sieve of Eratosthenes” and the code did something else, the reviewer only knows the **task** + **code**, not the research notes.

---

## Topic 18 vs this lab

| | Topic 18 (`assistant.py`) | This lab (`main.py`) |
|--|---------------------------|----------------------|
| How the next step is chosen | LLM #1 returns a **tool name** or `none` | Python **always** runs research → code → review |
| Tools | `tools.py` on your machine | none |
| Loop | `while True` until `quit` | one task, then process ends |
| LLM count per user line | up to **2** (plan + speak) | always **3** |
| Chat history | none (same as here) | none |

```text
Topic 18                         This lab
─────────────────────────────    ────────────────────────────────
You: time                        You: write a prime checker
LLM: choose_tool → name          Python: research(task)     LLM #1
Python: get_current_time()       Python: write_code(...)    LLM #2
LLM: phrase the answer           Python: review(...)        LLM #3
```

---

## Code walkthrough — shared LLM setup

Copied in **each** of `research_agent.py`, `coding_agent.py`, `reviewer_agent.py`:

```python
load_dotenv(Path(__file__).resolve().parents[2] / ".env")
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("OPENAI_MODEL") or os.getenv("MODEL_NAME") or "gpt-4.1-mini"
```

| Line | Meaning |
|------|---------|
| First `load_dotenv(...)` | Repo-root `.env` (`27_…/PROJECT_1` → `AI_LEARNING`) |
| Second `load_dotenv()` | Optional local override |
| `OpenAI(api_key=...)` | Official API; no `base_url` |
| `MODEL` | Same model string for all three agents |

`parents[2]`: `__file__` is e.g. `.../PROJECT_1/research_agent.py` → parent `PROJECT_1` → parent `27_MULTI-AGENT_…` → parent `AI_LEARNING` (where `.env` lives).

Import side effect: `from research_agent import research` already creates a client. Then coding and reviewer do it again. Three clients, one key — not three conversations.

---

## `research_agent.py` — LLM #1

```python
def research(task):
    prompt = f""" ... Task:\n{task} ... """
    response = client.chat.completions.create(model=MODEL, messages=[{"role": "user", "content": prompt}])
    return response.choices[0].message.content
```

| Piece | Meaning |
|-------|---------|
| `task` | Raw string from `input()` — no extra wrapping in the manager |
| Prompt role | “You are a Research Agent” is **inside the user message**, not a separate `role: system` |
| Output shape | concepts, facts, examples — **for another AI agent**, not a blog |
| Return | `message.content` (string or `None` if the API omitted it) |

There is no `temperature=` — API default.

---

## `coding_agent.py` — LLM #2

```python
def write_code(task, research):
```

The second parameter is named `research` — it is **the string LLM #1 returned**, not a library and not a web search.

The prompt pastes **both** `task` and `research` so the coder can follow the notes. If research is wrong, the code often follows that wrongness. That is why a reviewer exists.

Asked to return: (1) short explanation (2) complete Python.

---

## `reviewer_agent.py` — LLM #3

```python
def review(task, code):
```

`code` is LLM #2’s **full** reply (explanation + fences), not a parsed `.py` file. The reviewer never `exec`s it.

Checklist in the prompt: correctness, Python syntax, logic, missing issues, possible improvements.

---

## `manager.py` — no LLM

```python
def run_manager(task):
    print("\nManager → Research Agent")
    research_result = research(task)
    print("\nManager → Coding Agent")
    code_result = write_code(task, research_result)
    print("\nManager → Reviewer Agent")
    review_result = review(task, code_result)
    return {"research": research_result, "code": code_result, "review": review_result}
```

| Line | LLM? | Why |
|------|------|-----|
| `print("Manager → …")` | No | Progress only; printed **before** that agent’s API call |
| `research(task)` | **Yes (#1)** | Waits until the HTTP response returns |
| `write_code(task, research_result)` | **Yes (#2)** | Cannot start until #1 finished |
| `review(task, code_result)` | **Yes (#3)** | Cannot start until #2 finished |
| `return {…}` | No | Keys must match what `main.py` prints |

If LLM #1 fails (network / key), #2 and #3 never run.

This is a **workflow** (fixed graph), not an **agent loop** that decides “I am done.”

---

## `main.py` — no LLM

```python
task = input("\nEnter your task: ")
result = run_manager(task)
print(result["research"])
print(result["code"])
print(result["review"])
```

| Line | Meaning |
|------|---------|
| Banner prints | Zero API calls so far |
| `input(...)` | Blocking; empty string is still a task (three wasted calls) |
| `run_manager(task)` | All three LLMs happen **inside** this one line |
| `result["research"]` etc. | Same strings the manager stored — no extra model call to “format” them |

`if __name__ == "__main__":` means `python main.py` runs `main()`, but `import main` from another file would not.

---

## What each LLM receives (example)

Suppose you type: `Write a Python function that checks if a number is prime`

**LLM #1 user message** (shortened):

```text
You are a Research Agent.
...
Task:
Write a Python function that checks if a number is prime
Provide: 1. Important concepts  2. Key facts  3. Relevant examples
Keep the response concise and useful for another AI agent.
```

**LLM #2** also gets that same task **plus** whatever #1 returned under `Research:`.

**LLM #3** gets the same task under `Task:` and #2’s full text under `Solution:`. It does **not** get the research notes.

All three use `messages=[{"role": "user", "content": prompt}]` only — no `system` role, no history.

---

## Sample session (your run)

Task typed: `Explain python decorators and explain eith code example.`  
Wording of the three blocks **changes every run**. The **shape** (three headings, three API calls) does not.

| Step | You see | API? |
|------|---------|------|
| Banner | immediately | No |
| `Enter your task:` | waiting | No |
| `Manager → Research Agent` | then a pause | **LLM #1** |
| `Manager → Coding Agent` | then a pause | **LLM #2** |
| `Manager → Reviewer Agent` | then a pause | **LLM #3** |
| RESEARCH / CODE / REVIEW | after all three | No extra calls |

What this run shows about the **pipeline** (not about decorators as a topic):

| Observation | Why it happens in *this* code |
|-------------|-------------------------------|
| RESEARCH already includes full `@my_decorator` / `@repeat` / class-decorator examples | LLM #1 is still a chat model. “Research” is **not** a web search — it can write code in the notes. |
| CODE looks like a rewrite of those same three examples | LLM #2’s prompt is `Task` + `Research`. It followed the notes closely instead of inventing a new demo. |
| REVIEW talks about return values, error handling, logging — not “run this file” | LLM #3 **reads** the CODE text. It never `exec`s the snippets. |
| Typos in the task (`eith`) still got a sensible answer | The models guessed intent. The manager does not spell-check. |

```bash
python main.py
```

````text
==================================================
 MULTI-AGENT AI SYSTEM
==================================================

Enter your task: Explain python decorators and explain eith code example.

Manager → Research Agent

Manager → Coding Agent

Manager → Reviewer Agent

==================================================
 RESEARCH
==================================================
### Python Decorators

**1. Important Concepts:**
- **Function as First-Class Citizens**: In Python, functions can be passed around as arguments, returned from other functions, and assigned to variables.
- **Higher-Order Functions**: Functions that either take other functions as arguments or return them as results.
- **Inner Functions**: Functions defined within another function, which can access the enclosing function's scope.
- **Wrapper Function**: A common pattern in decorators that adds functionality to an existing function without modifying its structure.

**2. Key Facts:**
- Decorators provide a simple syntax for calling higher-order functions, utilizing the `@decorator_name` syntax.
- They are widely used in frameworks (like Flask, Django) for pre-processing and post-processing tasks.
- They can be stacked, meaning multiple decorators can be applied to a single function.

**3. Relevant Examples:**

**Basic Decorator Example:**
```python
def my_decorator(func):
    def wrapper():
        print("Something is happening before the function is called.")
        func()
        print("Something is happening after the function is called.")
    return wrapper

@my_decorator
def say_hello():
    print("Hello!")

say_hello()
```
*Output:*
```
Something is happening before the function is called.
Hello!
Something is happening after the function is called.
```

**Decorator with Arguments:**
```python
def repeat(num_times):
    def decorator_repeat(func):
        def wrapper(*args, **kwargs):
            for _ in range(num_times):
                func(*args, **kwargs)
        return wrapper
    return decorator_repeat

@repeat(3)
def greet(name):
    print(f"Hello, {name}!")

greet("Alice")
```
*Output:*
```
Hello, Alice!
Hello, Alice!
Hello, Alice!
```

**Class Decorators:**
```python
def add_method(cls):
    def new_method(self):
        return "New method added!"
    cls.new_method = new_method
    return cls

@add_method
class MyClass:
    def original_method(self):
        return "Original method!"

obj = MyClass()
print(obj.original_method())
print(obj.new_method())
```
*Output:*
```
Original method!
New method added!
```

### Summary
Python decorators are powerful tools for modifying or enhancing functions or classes in a clean, readable way. They encapsulate behavior, allowing for code reusability and separating concerns.

==================================================
 CODE
==================================================
### Explanation of Python Decorators

Python decorators are a powerful tool that allows you to modify or enhance functions or classes without changing their actual structure. This is achieved by wrapping a function in another function, known as a wrapper function. Decorators take advantage of Python's function-first class capabilities, allowing functions to be passed as arguments and returned from other functions. This enables a clean and readable way to augment functionality, enhancing reusability and separation of concerns in your code.

### Complete Python Code Examples

#### 1. Basic Decorator Example

```python
def my_decorator(func):
    def wrapper():
        print("Something is happening before the function is called.")
        func()
        print("Something is happening after the function is called.")
    return wrapper

@my_decorator
def say_hello():
    print("Hello!")

say_hello()
```
*Expected Output:*
```
Something is happening before the function is called.
Hello!
Something is happening after the function is called.
```

#### 2. Decorator with Arguments

```python
def repeat(num_times):
    def decorator_repeat(func):
        def wrapper(*args, **kwargs):
            for _ in range(num_times):
                func(*args, **kwargs)
        return wrapper
    return decorator_repeat

@repeat(3)
def greet(name):
    print(f"Hello, {name}!")

greet("Alice")
```
*Expected Output:*
```
Hello, Alice!
Hello, Alice!
Hello, Alice!
```

#### 3. Class Decorators

```python
def add_method(cls):
    def new_method(self):
        return "New method added!"
    cls.new_method = new_method
    return cls

@add_method
class MyClass:
    def original_method(self):
        return "Original method!"

obj = MyClass()
print(obj.original_method())
print(obj.new_method())
```
*Expected Output:*
```
Original method!
New method added!
```

### Summary of Key Points

- Decorators in Python allow for functionality to be added to functions or methods quickly.
- They use the `@decorator_name` syntax for easy application.
- Decorators can take parameters, enabling customizable behavior.
- They promote code reuse and help maintain clean architecture by separating cross-cutting concerns in your code.

==================================================
 REVIEW
==================================================
### Review of the Python Decorators Explanation

1. **Correctness**:
   - The explanation of Python decorators is accurate. It correctly describes how decorators modify functions by wrapping them with additional functionality via a wrapper function.

2. **Python Syntax**:
   - The syntax used in the code examples is correct. The examples demonstrate the use of decorators effectively and are formatted properly for readability.

3. **Logic**:
   - The logical flow of the explanation is sound. Each code example builds on the previous one from a basic decorator to more complex implementations, including decorators with arguments and class-level decorators. This progression aids in understanding.

4. **Missing Issues**:
   - There are no significant missing issues in the explanation or examples. However, it would be beneficial to mention that decorators can also be used to modify the behavior of class methods and to handle return values from the wrapped function (especially in the second example).

5. **Possible Improvements**:
   - **Return Values**: In the second example with the `repeat` decorator, the return value from the decorated function is not captured or returned in the wrapper, which could be misleading. It would be insightful to address how to handle and return values correctly if needed.
   - **Error Handling**: A brief note about error handling when using decorators could enhance the explanation, acknowledging that decorators should ideally handle exceptions from the decorated function gracefully.
   - **Real-world Applications**: Providing some real-world scenarios or common use cases for decorators (e.g., logging, access control) could enrich the understanding of why decorators are valuable.
   - **Timing Measurement Example**: A practical example that shows how decorators could be used for profiling or measuring execution time could further illustrate their usefulness.

### Overall Impression
The solution is well-structured and provides a clear and comprehensive overview of Python decorators. It effectively uses examples to demonstrate key concepts and adheres to correct syntax and logic. The recommended improvements could further enhance clarity and practical utility.
````

---

## Do you need `OPENAI_API_KEY`?

| What you do | API key needed? |
|-------------|-----------------|
| Run `python main.py` and quit the process before typing | **No** (no `create` yet) — but `input` still waits |
| Type any task (even empty Enter) | **Yes** — three calls |

Unlike Topic 18 `quit` (zero LLMs), this script has **no** skip path after you submit a task.

---

## What this is not

| Not this | That lives in |
|----------|----------------|
| Planner picking a **tool name** | Topic 18 |
| `while` loop until `FINISH` | Topic 20 |
| MCP servers / registry | Topics 19–23 |
| Reviewer **executing** or **patching** the code | not in this folder |
| Parallel agents / debate / voting | later (not this lab) |

---

## Try next

- Change **only** the research prompt (“always recommend using a set of primes”) and see how the **code** follows it.  
- Give a vague task (`make a website`) vs a tiny one (`function is_even(n)`) and compare the review.  
- After a run, copy the CODE block into a file yourself and run it — the reviewer never did that for you.  
- Point `OPENAI_MODEL` at a stronger model if the Python is sloppy.

---

## Full source (short files)

### `main.py`

```python
from manager import run_manager


def main():
    print("=" * 50)
    print(" MULTI-AGENT AI SYSTEM")
    print("=" * 50)
    task = input("\nEnter your task: ")
    result = run_manager(task)
    print("\n" + "=" * 50)
    print(" RESEARCH")
    print("=" * 50)
    print(result["research"])
    print("\n" + "=" * 50)
    print(" CODE")
    print("=" * 50)
    print(result["code"])
    print("\n" + "=" * 50)
    print(" REVIEW")
    print("=" * 50)
    print(result["review"])


if __name__ == "__main__":
    main()
```

### `manager.py`

```python
from coding_agent import write_code
from research_agent import research
from reviewer_agent import review


def run_manager(task):
    print("\nManager → Research Agent")
    research_result = research(task)
    print("\nManager → Coding Agent")
    code_result = write_code(task, research_result)
    print("\nManager → Reviewer Agent")
    review_result = review(task, code_result)
    return {"research": research_result, "code": code_result, "review": review_result}
```

The three agent files share the same dotenv / `OpenAI` / `MODEL` header. Each differs only in `def` name and the prompt string — see the `.py` files next to this note.
