# LangSmith — observability & evaluation (LangChain ecosystem)

Chapter notes for **Souvik’s** AI learning journey (folder `29_LANGSMITH`).

**Product:** [LangSmith — Agent & LLM Observability and Evals](https://langsmith.com)  
**Dashboard / API keys:** [smith.langchain.com](https://smith.langchain.com)

General AI observability (OTel, **Langfuse** on Podman): [`25_AI_Observability_and_LLMOps/`](../25_AI_Observability_and_LLMOps/).

Read in order:

| # | Note | Topic |
|---|------|--------|
| 1 | [`1_introduction_to_langsmith.md`](./1_introduction_to_langsmith.md) | §69.1 — tracing, eval metrics, Langfuse/OTel comparison, env setup |
| 2 | [`2_langchain_langgraph_and_langsmith_together.md`](./2_langchain_langgraph_and_langsmith_together.md) | §70 — LangChain + LangGraph + LangSmith |
| 3 | [`3_why_the_langsmith_platform_and_when_to_use_it.md`](./3_why_the_langsmith_platform_and_when_to_use_it.md) | Why the UI matters, agentic RAG loop, when you need it |

### Script (work in progress)

| File | Status |
|------|--------|
| [`LANGCHAIN_LANGGRAPH_LANGSMITH.py`](./LANGCHAIN_LANGGRAPH_LANGSMITH.py) | LangGraph + Serper tool loop — document when stable |

**Builds on:** [`28_LANGGRAPH/`](../28_LANGGRAPH/) · [`13_LANGCHAIN/`](../13_LANGCHAIN/) · [`25_AI_Observability_and_LLMOps/`](../25_AI_Observability_and_LLMOps/) · [`22_`](../22_ADVANCED_RAG_HYBRID_SEARCH_RE-RANK_FAISS/) RAG

**Docs:** [LangSmith documentation](https://docs.smith.langchain.com/)