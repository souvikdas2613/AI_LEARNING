# Welcome to the learning journey with **Souvik**

This is **Souvik’s** personal AI learning space — notes, practice scripts, and small experiments while exploring LLMs, prompts, Gradio, and more.

---

## Why people should read this

If you are new to AI and feel lost in big words, this journey is for you.

**Souvik** is learning AI the practical way — not only theory, but small programs you can run, break, and understand. Each folder builds on the last:

- start with *what AI even is*
- make your first real LLM calls (cloud + local)
- learn how prompts work
- understand tokens and how chat “memory” really works
- build simple Gradio UIs and chatbots
- teach the LLM to use **tools** (real Python functions) for accurate answers
- understand **AI Agents** — brain (LLM) + body (tools) working toward a goal
- explore **Hugging Face** — open models, Hub, transformers, Spaces
- use **Google Colab** — cloud notebooks + GPUs for heavier model experiments
- learn **quantization** — load big models with fewer bits (8-bit / 4-bit)
- try **audio transcription** — free HF Whisper vs paid OpenAI API
- use **RAG** — ground LLM answers in your own documents (retrieval + generation)
- learn **LangChain** — models, prompts, indexes, memory, chains, and agents
- understand **datasets** — what they are, train/val/test, Kaggle, and RAG evaluation
- practice **model fine-tuning** — specialize a pre-trained LLM on a small task dataset
- learn **LoRA** — efficient fine-tuning with small adapter weights (and **QLoRA** with quantization)
- use **Modal** — run Python and GPU workloads in the cloud from your code
- build a **mini AI agent** — planner LLM picks a tool, Python runs it, answer LLM replies
- learn **MCP** — Model Context Protocol (“USB-C” for connecting AI apps to tools and data)
- run an **MCP agent loop** — state + planner + tools until `FINISH` (multi-step, not one-shot)
- learn **memory engineering** — what AI should remember across sessions (not just this prompt)
- go beyond basic RAG — **FAISS**, hybrid search, and **re-ranking** for stronger retrieval
- estimate **LLM API carbon footprint** — tokens → **CO₂e** with **SAEF** (SOMA AI emission factors)
- **AI Observability & LLMOps** — logs, metrics, traces; operating LLM apps beyond the demo
- **Multimodal AI & vision-language models** — images (and later docs, charts, video) with LLMs; start with **26.1** theory
- **Multi-agent orchestration** — a manager runs specialist LLMs in a pipeline (research → code → review)
- **LangGraph** — stateful graphs for controlled agent workflows (state, nodes, edges, compile, invoke)
- **LangSmith** — trace, debug, and evaluate LangChain/LangGraph (and other) LLM apps

These notes are written in plain language, with step-by-step explanations, so beginners can follow along without fear.  
If **Souvik** can learn it this way, you can too.

---

## Index

| # | Topic | What’s inside |
|---|--------|----------------|
| 0 | [`0_WHAT_IS_AI`](0_WHAT_IS_AI/) | Basics — what AI / ML / DL / generative AI mean |
| 1 | [`1_PRACTICE_ON_OLLAMA_and_OPENAI`](1_PRACTICE_ON_OLLAMA_and_OPENAI/) | First API calls — OpenAI cloud + local Ollama; chat `role`s + memory |
| 2 | [`2_USER_PROMPT_SYSTEM_PROMPT`](2_USER_PROMPT_SYSTEM_PROMPT/) | System prompt vs user prompt |
| 3 | [`3_LLMs_and_TOKENS`](3_LLMs_and_TOKENS/) | What an LLM is, features, tokens, stateless calls |
| 4 | [`4_GRADIO`](4_GRADIO/) | Gradio UIs + chatbot with chat history |
| 5 | [`5_TOOLS_FUNCTIONS`](5_TOOLS_FUNCTIONS/) | LLM tools / function calling (FlightAI ticket price) |
| 6 | [`6_AGENTS_AND_TOOLS`](6_AGENTS_AND_TOOLS/) | AI Agents theory — workflows, frameworks, tools (hands-on mini agent → topic 18) |
| 7 | [`7_HUGGING_FACE`](7_HUGGING_FACE/) | Hugging Face — Hub, pipelines, Spaces |
| 8 | [`8_GOOGLE_COLAB`](8_GOOGLE_COLAB/) | Google Colab — cloud notebooks, GPUs, secrets |
| 9 | [`9_QUANTIZATION`](9_QUANTIZATION/) | Quantization — 8-bit / 4-bit, BitsAndBytes |
| 10 | [`10_AUDIO_TRANSCRIPTION`](10_AUDIO_TRANSCRIPTION/) | Audio → text — free HF Whisper vs paid OpenAI |
| 11 | [`11_PYTHON_CPP_CODE_CONVERSION`](11_PYTHON_CPP_CODE_CONVERSION/) | LLM ports Python → C++ (prompt + save `.cpp`) |
| 12 | [`12_RAG_Retrieval_Augmented_Generation`](12_RAG_Retrieval_Augmented_Generation/) | RAG — read `1_` … `8_` (start [`1_introduction_to_rag.md`](12_RAG_Retrieval_Augmented_Generation/1_introduction_to_rag.md)) |
| 13 | [`13_LANGCHAIN`](13_LANGCHAIN/) | LangChain — read `1_` … `10_` (start [`1_introduction_to_langchain.md`](13_LANGCHAIN/1_introduction_to_langchain.md)) |
| 14 | [`14_DATASETS`](14_DATASETS/) | Datasets — start [`1_what_is_a_dataset.md`](14_DATASETS/1_what_is_a_dataset.md) |
| 15 | [`15_MODEL_FINE_TUNING`](15_MODEL_FINE_TUNING/) | Fine-tuning — start [`1_fine_tuning_in_llm.md`](15_MODEL_FINE_TUNING/1_fine_tuning_in_llm.md) |
| 16 | [`16_LORA`](16_LORA/) | LoRA / QLoRA — read `1_` … `3_` in [`16_LORA/`](16_LORA/) |
| 17 | [`17_MODAL`](17_MODAL/) | Modal — start [`1_what_is_modal.md`](17_MODAL/1_what_is_modal.md) |
| 18 | [`18_AI_AGENTS_INTRO`](18_AI_AGENTS_INTRO/) | Mini AI agent — read `1_` → `2_` (start [`README.md`](18_AI_AGENTS_INTRO/README.md)) |
| 19 | [`19_MCP_MODEL_CONTEXT_PROTOCOL`](19_MCP_MODEL_CONTEXT_PROTOCOL/) | MCP — read `1_` … `5_` (start [`README.md`](19_MCP_MODEL_CONTEXT_PROTOCOL/README.md)) |
| 20 | [`20_MCP_AGENT_LOOP`](20_MCP_AGENT_LOOP/) | Looping MCP agent — state + planner + `FINISH` (start [`README.md`](20_MCP_AGENT_LOOP/README.md)) |
| 21 | [`21_MEMORY_ENGINEERING`](21_MEMORY_ENGINEERING/) | Memory — intro · [`PROJECT_1`](21_MEMORY_ENGINEERING/PROJECT_1/1_semantic_memory_lab.md) · [`PROJECT_2`](21_MEMORY_ENGINEERING/PROJECT_2/2_mcp_agent_semantic_memory.md) · [`PROJECT_3`](21_MEMORY_ENGINEERING/PROJECT_3/3_memory_extraction_agent.md) |
| 22 | [`22_ADVANCED_RAG_HYBRID_SEARCH_RE-RANK_FAISS`](22_ADVANCED_RAG_HYBRID_SEARCH_RE-RANK_FAISS/) | Advanced RAG — FAISS, hybrid search, re-rank (start [`README.md`](22_ADVANCED_RAG_HYBRID_SEARCH_RE-RANK_FAISS/README.md)) |
| 24 | [`24_SOMA_AI_CARBON_FOOTPRINT`](24_SOMA_AI_CARBON_FOOTPRINT/) | SAEF — estimate CO₂e from LLM API tokens (start [`README.md`](24_SOMA_AI_CARBON_FOOTPRINT/README.md)) |
| 25 | [`25_AI_Observability_and_LLMOps`](25_AI_Observability_and_LLMOps/) | Observability + LLMOps — start [`README.md`](25_AI_Observability_and_LLMOps/README.md) |
| 26 | [`26_MULTIMODAL_AI_VISION_LANGUAGE_MODELS`](26_MULTIMODAL_AI_VISION_LANGUAGE_MODELS/) | Multimodal / vision-language — **26.1** [`theory.md`](26_MULTIMODAL_AI_VISION_LANGUAGE_MODELS/01_MULTIMODAL_AI_FUNDAMENTALS/theory.md) · **26.2** [`theory.md`](26_MULTIMODAL_AI_VISION_LANGUAGE_MODELS/02_COMPUTER_VISION_FUNDAMENTALS/theory.md) |
| 27 | [`27_MULTI-AGENT_SYSTEM_ORCHESTRATION`](27_MULTI-AGENT_SYSTEM_ORCHESTRATION/) | Multi-agent pipeline — manager + research / coding / reviewer (start [`README.md`](27_MULTI-AGENT_SYSTEM_ORCHESTRATION/README.md)) |
| 28 | [`28_LANGGRAPH`](28_LANGGRAPH/) | LangGraph — intro + building blocks: state, nodes, edges, `StateGraph` (start [`1_introduction_and_building_blocks_of_langgraph.md`](28_LANGGRAPH/1_introduction_and_building_blocks_of_langgraph.md)) |
| 29 | [`29_LANGSMITH`](29_LANGSMITH/) | LangSmith — observability & eval for LC/LG apps (start [`README.md`](29_LANGSMITH/README.md)) |

### Topic 1 highlight

- Notes: [`chat_message_roles.md`](1_PRACTICE_ON_OLLAMA_and_OPENAI/chat_message_roles.md) — `system` / `user` / `assistant` in the Chat API  
- Scripts: [`Test_OPENAI_LLM_with_openAI.py`](1_PRACTICE_ON_OLLAMA_and_OPENAI/Test_OPENAI_LLM_with_openAI.py) · [`Test_ollama_with_OPENAI.py`](1_PRACTICE_ON_OLLAMA_and_OPENAI/Test_ollama_with_OPENAI.py) · [`chat_conversation_memory_LLM.py`](1_PRACTICE_ON_OLLAMA_and_OPENAI/chat_conversation_memory_LLM.py)  

### Topic 5 highlight

- Chapter intro: [`5_TOOLS_FUNCTIONS/README.md`](5_TOOLS_FUNCTIONS/README.md) — what tools mean in AI  
- Step 1: [`helper_functions_and_demo.md`](5_TOOLS_FUNCTIONS/helper_functions_and_demo.md) — plain Python helpers + `demo_helper_functions.py`  
- Step 2: [`tool_functions_2_and_tools_2.md`](5_TOOLS_FUNCTIONS/tool_functions_2_and_tools_2.md) — personas, chat memory, keyword → `tools_2.py`  
- Step 3: [`tool_functions_1.py`](5_TOOLS_FUNCTIONS/tool_functions_1.py) · [`tool_functions_1.md`](5_TOOLS_FUNCTIONS/tool_functions_1.md) — OpenAI `tools=`, Gradio FlightAI  
- Related hands-on agent (planner picks tool by name): [`18_AI_AGENTS_INTRO/`](18_AI_AGENTS_INTRO/)  

### Topic 6 highlight

- Notes: [`agents_and_tools.md`](6_AGENTS_AND_TOOLS/agents_and_tools.md) — what is an Agent, workflow vs agent patterns, frameworks, LLM brain, tools theory  
- Hands-on mini agent (later): [`18_AI_AGENTS_INTRO/`](18_AI_AGENTS_INTRO/) — planner + tools + assistant loop  


### Topic 7 highlight

- Notes: [`what_is_huggingface.md`](7_HUGGING_FACE/what_is_huggingface.md) — Hugging Face Hub, `pipeline`, Spaces, inference APIs, create `HF_TOKEN`  
- Scripts: [`test_hugging_face_using_huggingFaceHUB.py`](7_HUGGING_FACE/test_hugging_face_using_huggingFaceHUB.py) · [`test_hugging_face_using_OPENAI.py`](7_HUGGING_FACE/test_hugging_face_using_OPENAI.py)  
- Script notes: [`test_hugging_face_using_huggingFaceHUB.md`](7_HUGGING_FACE/test_hugging_face_using_huggingFaceHUB.md) · [`test_hugging_face_using_OPENAI.md`](7_HUGGING_FACE/test_hugging_face_using_OPENAI.md)  
- Practice: [`colab_pipelines_explained.ipynb`](7_HUGGING_FACE/colab_pipelines_explained.ipynb) · [`colab_tokenizers_explained.ipynb`](7_HUGGING_FACE/colab_tokenizers_explained.ipynb)  

### Topic 8 highlight

- Notes: [`what_is_google_colab.md`](8_GOOGLE_COLAB/what_is_google_colab.md) — free tier limits, how to check GPU/usage, Colab vs local  
- Practice: [`colab_openai_and_hf.ipynb`](8_GOOGLE_COLAB/colab_openai_and_hf.ipynb) — OpenAI cloud vs Hugging Face router (same `openai` package)  

### Topic 9 highlight

- Notes: [`what_is_quantization.md`](9_QUANTIZATION/what_is_quantization.md) — fewer bits per weight, BitsAndBytesConfig, double quant, path to QLoRA  
- Practice: [`colab_quantization_explained.ipynb`](9_QUANTIZATION/colab_quantization_explained.ipynb) — Colab GPU 4-bit load + generate  

### Topic 10 highlight

- Practice: [`colab_audio_transcription.ipynb`](10_AUDIO_TRANSCRIPTION/colab_audio_transcription.ipynb) — free HF Whisper vs paid `gpt-4o-mini-transcribe`  

### Topic 11 highlight

- Script: [`python_code_to_CPP_code_Conversion.py`](11_PYTHON_CPP_CODE_CONVERSION/python_code_to_CPP_code_Conversion.py)  
- Notes: [`python_code_to_CPP_code_Conversion.md`](11_PYTHON_CPP_CODE_CONVERSION/python_code_to_CPP_code_Conversion.md)  

### Topic 12 highlight

- Read in order **`1_` → `8_`** in [`12_RAG_Retrieval_Augmented_Generation/`](12_RAG_Retrieval_Augmented_Generation/)  
- [`1_introduction_to_rag.md`](12_RAG_Retrieval_Augmented_Generation/1_introduction_to_rag.md) — what an **FM** is, what RAG is, knowledge gap, vs fine-tuning  
- Script: [`keyword_rag_gradio_chat.py`](12_RAG_Retrieval_Augmented_Generation/keyword_rag_gradio_chat.py) · Notes: [`keyword_rag_gradio_chat.md`](12_RAG_Retrieval_Augmented_Generation/keyword_rag_gradio_chat.md) — dictionary keyword RAG + Gradio chat  
- [`2_rag_architecture_and_workflow.md`](12_RAG_Retrieval_Augmented_Generation/2_rag_architecture_and_workflow.md) — ingest, retrieve, augment, generate; 6-step query flow  
- [`3_lm_types_and_embeddings.md`](12_RAG_Retrieval_Augmented_Generation/3_lm_types_and_embeddings.md) — autoregressive vs autoencoding; BERT / OpenAI embeddings  
- Hands-on: [`text_embedding_3_small.md`](12_RAG_Retrieval_Augmented_Generation/text_embedding_3_small.md) · [`embedding_demo.py`](12_RAG_Retrieval_Augmented_Generation/embedding_demo.py) · [`embedding_demo.md`](12_RAG_Retrieval_Augmented_Generation/embedding_demo.md) — OpenAI embeddings API first vector  
- [`cosine_similarity.md`](12_RAG_Retrieval_Augmented_Generation/cosine_similarity.md) — compare embedding vectors; cosine vs distance; why dot product works when normalized  
- [`4_building_rag_challenges.md`](12_RAG_Retrieval_Augmented_Generation/4_building_rag_challenges.md) — freshness, scale, relevance, bias, metrics; Bedrock KB note  
- [`5_ragas_evaluation.md`](12_RAG_Retrieval_Augmented_Generation/5_ragas_evaluation.md) — faithfulness, answer relevancy, context recall/precision  
- [`6_vector_store.md`](12_RAG_Retrieval_Augmented_Generation/6_vector_store.md) — embeddings storage, similarity search, popular vector DBs, full RAG diagram  
- [`7_mrr_mean_reciprocal_rank.md`](12_RAG_Retrieval_Augmented_Generation/7_mrr_mean_reciprocal_rank.md) — MRR — rank of first relevant result  
- [`8_recall_precision_at_k.md`](12_RAG_Retrieval_Augmented_Generation/8_recall_precision_at_k.md) — Recall@K & Precision@K  


### Topic 13 highlight

- Read in order **`1_` → `10_`** in [`13_LANGCHAIN/`](13_LANGCHAIN/) — note number matches filename (`5_` = note 5 of 10)
- [`1_introduction_to_langchain.md`](13_LANGCHAIN/1_introduction_to_langchain.md) — what LangChain is, components, chains, LCEL (light touch)
- [`4_langchain_vs_langgraph.md`](13_LANGCHAIN/4_langchain_vs_langgraph.md) — toolbox vs graph orchestration
- [`6_indexes_loaders_retrievers_vector_stores.md`](13_LANGCHAIN/6_indexes_loaders_retrievers_vector_stores.md) — loaders, retrievers, vector stores (RAG path)
- [`9_agents.md`](13_LANGCHAIN/9_agents.md) — agents as reasoning + tools  
- [`10_embeddings_and_vector_store.md`](13_LANGCHAIN/10_embeddings_and_vector_store.md) — chunk → embedding → Chroma
- Practice: [`rag_langchain_chunks_vector_db_visualization.ipynb`](13_LANGCHAIN/rag_langchain_chunks_vector_db_visualization.ipynb) — chunk → embed → Chroma → t-SNE (`13_LANGCHAIN/knowledge-base/`)
- Practice: [`rag_langchain_retriever_qa_gradio.ipynb`](13_LANGCHAIN/rag_langchain_retriever_qa_gradio.ipynb) — retrieve from that Chroma DB → LLM Q&A + Gradio

### Topic 14 highlight

- Notes: [`1_what_is_a_dataset.md`](14_DATASETS/1_what_is_a_dataset.md) — data vs dataset, rows/columns, train/val/test, **data curation**, labeled vs unlabeled, Kaggle, RAG evaluation (Recall@K / Precision@K / MRR)
- Script: [`amazon_appliances_dataset_simple.py`](14_DATASETS/amazon_appliances_dataset_simple.py) — load → filter price → train/val/test
- Script notes: [`2_amazon_appliances_dataset_simple.md`](14_DATASETS/2_amazon_appliances_dataset_simple.md) — line-by-line explanation of that script
- Scripts: [`working_with_DATASET.py`](14_DATASETS/working_with_DATASET.py) + [`items.py`](14_DATASETS/items.py) — HF load → `Item` objects → training/test prompts
- Script notes: [`3_working_with_dataset_and_items.md`](14_DATASETS/3_working_with_dataset_and_items.md) — explain both files together
- Script: [`preprocess_product_with_llm_simple.py`](14_DATASETS/preprocess_product_with_llm_simple.py) — Day 2 idea: rewrite one product with an LLM
- Script notes: [`4_preprocess_product_with_llm_simple.md`](14_DATASETS/4_preprocess_product_with_llm_simple.md) — pre-processing vs training; Ollama/Groq

### Topic 15 highlight

- Notes: [`1_fine_tuning_in_llm.md`](15_MODEL_FINE_TUNING/1_fine_tuning_in_llm.md) — what LLM fine-tuning is; RAG = knowledge at inference, FT = behavior; when to combine them
- Practice: [`simple_finetune.ipynb`](15_MODEL_FINE_TUNING/simple_finetune.ipynb) — products → chat messages → JSONL → optional OpenAI job
- Sample data: [`jsonl_simple/`](15_MODEL_FINE_TUNING/jsonl_simple/)

### Topic 16 highlight

- Notes: [`1_what_is_lora.md`](16_LORA/1_what_is_lora.md) — PEFT, LoRA formula, rank/alpha, when to combine with RAG  
- Notes: [`2_what_is_qlora.md`](16_LORA/2_what_is_qlora.md) — 4-bit base + LoRA adapters, LoRA vs QLoRA, RAG + QLoRA, open models  
- Notes: [`3_hyperparameters.md`](16_LORA/3_hyperparameters.md) — hyperparameters vs parameters; `n_epochs`, `batch_size`, common training knobs  
- Practice: [`prepare_sft_prompt_data.ipynb`](16_LORA/prepare_sft_prompt_data.ipynb) — build prompt/completion pairs for LoRA/SFT (tokenizer, cutoffs, Hub) with line-by-line notes

### Topic 17 highlight

- Notes: [`1_what_is_modal.md`](17_MODAL/1_what_is_modal.md) — what Modal is, install/auth, `.local()` vs `.remote()`, secrets, GPUs, vs Colab  
- Script: [`hello.py`](17_MODAL/hello.py) · Notes: [`2_hello_py.md`](17_MODAL/2_hello_py.md) — Modal `App`, `Image`, `@app.function`  
- Script: [`TEST_MODAL.py`](17_MODAL/TEST_MODAL.py) · Notes: [`3_test_modal_py.md`](17_MODAL/3_test_modal_py.md) — `.env` tokens, `local()` vs `remote()` smoke test  
- Script: [`llama.py`](17_MODAL/llama.py) · Notes: [`4_llama_py.md`](17_MODAL/4_llama_py.md) — easy **Llama 3.2 3B Instruct** Q&A on Modal (no LoRA)  
- Script: [`TEST_MODAL_LLAMA.py`](17_MODAL/TEST_MODAL_LLAMA.py) · Notes: [`5_test_modal_llama_py.md`](17_MODAL/5_test_modal_llama_py.md) — run Llama via `generate.remote()` (see [`4_llama_py.md`](17_MODAL/4_llama_py.md))

### Topic 18 highlight

- Chapter intro: [`18_AI_AGENTS_INTRO/README.md`](18_AI_AGENTS_INTRO/README.md) — read order + quick start  
- Notes: [`1_what_is_ai_agent.md`](18_AI_AGENTS_INTRO/1_what_is_ai_agent.md) — chatbot vs agent, brain + body, observe → plan → act → speak  
- Scripts: [`tools.py`](18_AI_AGENTS_INTRO/tools.py) · [`planner.py`](18_AI_AGENTS_INTRO/planner.py) · [`assistant.py`](18_AI_AGENTS_INTRO/assistant.py) — entry point `python assistant.py`  
- Script notes: [`2_assistant_planner_tools.md`](18_AI_AGENTS_INTRO/2_assistant_planner_tools.md) — line-by-line + sample session (`time` / `dice` / `password` / capital / `bye` vs `quit`)  
- Builds on: [`5_TOOLS_FUNCTIONS`](5_TOOLS_FUNCTIONS/) (keywords → tools) · theory [`agents_and_tools.md`](6_AGENTS_AND_TOOLS/agents_and_tools.md)  

### Topic 19 highlight

- Chapter intro: [`19_MCP_MODEL_CONTEXT_PROTOCOL/README.md`](19_MCP_MODEL_CONTEXT_PROTOCOL/README.md) — read `1_` → `5_` in order  
- [`1_introduction.md`](19_MCP_MODEL_CONTEXT_PROTOCOL/1_introduction.md) · … · [`6_fastmcp.md`](19_MCP_MODEL_CONTEXT_PROTOCOL/6_fastmcp.md) — FastMCP concepts  
- Lab **PROJECT_1**: [`weather.py`](19_MCP_MODEL_CONTEXT_PROTOCOL/PROJECT_1/weather.py) · [`7_weather_py.md`](19_MCP_MODEL_CONTEXT_PROTOCOL/PROJECT_1/7_weather_py.md) — NWS MCP server, Cursor `mcp.json`, line-by-line  
- Lab **PROJECT_2**: [`8_mcp_client_lab.md`](19_MCP_MODEL_CONTEXT_PROTOCOL/PROJECT_2/8_mcp_client_lab.md) — `server.py` + `mcp_client.py` + `test_client.py` (`python test_client.py`)  
- Builds on: [`18_AI_AGENTS_INTRO/`](18_AI_AGENTS_INTRO/) · [`5_TOOLS_FUNCTIONS/`](5_TOOLS_FUNCTIONS/)  

### Topic 20 highlight

- Chapter intro: [`20_MCP_AGENT_LOOP/README.md`](20_MCP_AGENT_LOOP/README.md) — state + while-loop vs PROJECT_3 one-shot  
- Lab **PROJECT_1**: [`1_mcp_agent_loop.md`](20_MCP_AGENT_LOOP/PROJECT_1/1_mcp_agent_loop.md) — who calls whom, loop, planner `FINISH`, sample two-tool run  
- Entry: [`runner.py`](20_MCP_AGENT_LOOP/PROJECT_1/runner.py) (`python runner.py`) · state smoke: [`test_state.py`](20_MCP_AGENT_LOOP/PROJECT_1/test_state.py)  
- Lab **PROJECT_2**: [`2_mcp_task_agent_loop.md`](20_MCP_AGENT_LOOP/PROJECT_2/2_mcp_task_agent_loop.md) — task decomposition + `TASK`/`TOOL` loop  
- Entry: [`runner.py`](20_MCP_AGENT_LOOP/PROJECT_2/runner.py) (`python runner.py`)  
- Builds on: [`19_MCP_MODEL_CONTEXT_PROTOCOL/PROJECT_3/`](19_MCP_MODEL_CONTEXT_PROTOCOL/PROJECT_3/)  

### Topic 21 highlight

- Chapter intro: [`1_introduction_to_memory_engineering.md`](21_MEMORY_ENGINEERING/1_introduction_to_memory_engineering.md) — four memory types, RAG vs memory, context vs memory  
- Lab **PROJECT_1**: [`1_semantic_memory_lab.md`](21_MEMORY_ENGINEERING/PROJECT_1/1_semantic_memory_lab.md) — `python test_memory.py` · SQLite + `min_score` / `max_results`  
- Lab **PROJECT_2**: [`2_mcp_agent_semantic_memory.md`](21_MEMORY_ENGINEERING/PROJECT_2/2_mcp_agent_semantic_memory.md) — `python runner.py` · Ch20 task agent + retrieve/save · smoke: [`test_memory.py`](21_MEMORY_ENGINEERING/PROJECT_2/test_memory.py)  
- Lab **PROJECT_3**: [`3_memory_extraction_agent.md`](21_MEMORY_ENGINEERING/PROJECT_3/3_memory_extraction_agent.md) — PROJECT_2 + [`memory_extractor.py`](21_MEMORY_ENGINEERING/PROJECT_3/memory_extractor.py) · smoke: [`test_memory_extractor.py`](21_MEMORY_ENGINEERING/PROJECT_3/test_memory_extractor.py)  
- Builds on: [`12_RAG_Retrieval_Augmented_Generation/cosine_similarity.md`](12_RAG_Retrieval_Augmented_Generation/cosine_similarity.md) · [`20_MCP_AGENT_LOOP/PROJECT_2/`](20_MCP_AGENT_LOOP/PROJECT_2/)  

### Topic 22 highlight

- Chapter intro: [`22_ADVANCED_RAG_HYBRID_SEARCH_RE-RANK_FAISS/README.md`](22_ADVANCED_RAG_HYBRID_SEARCH_RE-RANK_FAISS/README.md) — FAISS · semantic lab · keyword lab · full `project/`  
- Labs: [`PROJECT_SEMANTIC_SEARCH/semantic_search.py`](22_ADVANCED_RAG_HYBRID_SEARCH_RE-RANK_FAISS/PROJECT_SEMANTIC_SEARCH/semantic_search.py) · [`PROJECT_KEYWORD_SEARCH/keyword_search.py`](22_ADVANCED_RAG_HYBRID_SEARCH_RE-RANK_FAISS/PROJECT_KEYWORD_SEARCH/keyword_search.py) — one `.py` + `.md` each  
- Hybrid RAG: [`HYBRID_PROJECT/main.py`](22_ADVANCED_RAG_HYBRID_SEARCH_RE-RANK_FAISS/HYBRID_PROJECT/main.py) — Chroma + hybrid (no re-rank)
- Re-rank RAG (FAISS): [`FAISS_RE_RANK_PROJECT/rag.py`](22_ADVANCED_RAG_HYBRID_SEARCH_RE-RANK_FAISS/FAISS_RE_RANK_PROJECT/rag.py) — FAISS shortlist + cross-encoder
- Re-rank RAG (hybrid lab): [`RE_RANK_PROJECT/main.py`](22_ADVANCED_RAG_HYBRID_SEARCH_RE-RANK_FAISS/RE_RANK_PROJECT/main.py) — Chroma hybrid + cross-encoder  
- Builds on: [`12_RAG_Retrieval_Augmented_Generation/`](12_RAG_Retrieval_Augmented_Generation/) · [`13_LANGCHAIN/10_embeddings_and_vector_store.md`](13_LANGCHAIN/10_embeddings_and_vector_store.md) · [`21_MEMORY_ENGINEERING/1_introduction_to_memory_engineering.md`](21_MEMORY_ENGINEERING/1_introduction_to_memory_engineering.md)

### Topic 24 highlight

- Chapter intro: [`24_SOMA_AI_CARBON_FOOTPRINT/README.md`](24_SOMA_AI_CARBON_FOOTPRINT/README.md)  
- Notes: [`1_what_is_soma_ai_carbon_footprint.md`](24_SOMA_AI_CARBON_FOOTPRINT/1_what_is_soma_ai_carbon_footprint.md) — CO₂e, SAEF, one-line factor `F`, model class + region assumptions  
- Builds on: [`3_LLMs_and_TOKENS/`](3_LLMs_and_TOKENS/) · lab: [`LLM_Model_Evaluation_carbon_footprint.md`](24_SOMA_AI_CARBON_FOOTPRINT/LLM_Model_Evaluation_Carbon_Footprint/LLM_Model_Evaluation_carbon_footprint.md) (flow + code reference)  
- Official: [SOMA LLM token CO₂e formula](https://somaai.earth/ai-footprint/how-to/llm-token-co2e-formula) · dataset [Zenodo DOI](https://doi.org/10.5281/zenodo.20443585)

### Topic 25 highlight

- Chapter intro + **7-part roadmap**: [`25_AI_Observability_and_LLMOps/README.md`](25_AI_Observability_and_LLMOps/README.md)  
- **25.1:** [`1_what_is_ai_observability_and_llmops.md`](25_AI_Observability_and_LLMOps/1_what_is_ai_observability_and_llmops.md) — AI observability fundamentals  
- **25.2:** [`2_opentelemetry_fundamentals.md`](25_AI_Observability_and_LLMOps/2_opentelemetry_fundamentals.md) — OpenTelemetry theory (traces, spans, OTLP)  
- **25.3:** [`3_langfuse_setup_with_podman.md`](25_AI_Observability_and_LLMOps/3_langfuse_setup_with_podman.md) — Langfuse for RAG + Podman self-host (single part-3 note)  
- **25.4 app:** [`4_NAIVE_RAG_OBSERVABILITY_PROJECT/`](25_AI_Observability_and_LLMOps/4_NAIVE_RAG_OBSERVABILITY_PROJECT/) — topic-12 RAG copy; Langfuse instrumentation next  
- Builds on: [`12_…/MULTI_DOCS_FULL_REAL_RAG_EXAMPLE/rag.py`](12_RAG_Retrieval_Augmented_Generation/MULTI_DOCS_FULL_REAL_RAG_EXAMPLE/rag.py) · [`24_…/LLM_Model_Evaluation_Carbon_Footprint/`](24_SOMA_AI_CARBON_FOOTPRINT/LLM_Model_Evaluation_Carbon_Footprint/) · RAGAS · MCP agent loop

### Topic 26 highlight

- **26.1:** [`01_MULTIMODAL_AI_FUNDAMENTALS/theory.md`](26_MULTIMODAL_AI_VISION_LANGUAGE_MODELS/01_MULTIMODAL_AI_FUNDAMENTALS/theory.md) — modalities, fusion, vision-language models, limits  
- **26.2:** [`02_COMPUTER_VISION_FUNDAMENTALS/theory.md`](26_MULTIMODAL_AI_VISION_LANGUAGE_MODELS/02_COMPUTER_VISION_FUNDAMENTALS/theory.md) — theory; [`image_basics`](26_MULTIMODAL_AI_VISION_LANGUAGE_MODELS/02_COMPUTER_VISION_FUNDAMENTALS/image_basics.md) → [`image_classification.ipynb`](26_MULTIMODAL_AI_VISION_LANGUAGE_MODELS/02_COMPUTER_VISION_FUNDAMENTALS/image_classification.ipynb) (Colab) → [`object_detection.ipynb`](26_MULTIMODAL_AI_VISION_LANGUAGE_MODELS/02_COMPUTER_VISION_FUNDAMENTALS/object_detection.ipynb) (Colab)  
- **26.3:** [`vlm_architecture.md`](26_MULTIMODAL_AI_VISION_LANGUAGE_MODELS/03_VISION_LANGUAGE_MODELS/vlm_architecture.md) — VLM theory; [`image_input_pipeline.md`](26_MULTIMODAL_AI_VISION_LANGUAGE_MODELS/03_VISION_LANGUAGE_MODELS/image_input_pipeline.md) → [`image_input_pipeline.py`](26_MULTIMODAL_AI_VISION_LANGUAGE_MODELS/03_VISION_LANGUAGE_MODELS/image_input_pipeline.py) → [`visual_question_answering.py`](26_MULTIMODAL_AI_VISION_LANGUAGE_MODELS/03_VISION_LANGUAGE_MODELS/visual_question_answering.py)  
- Later parts: [`Coming_UP_Next.txt`](Coming_UP_Next.txt)  
- Builds on: [`3_LLMs_and_TOKENS/what_is_an_llm.md`](3_LLMs_and_TOKENS/what_is_an_llm.md) — you already use text LLMs; this chapter adds non-text inputs

### Topic 27 highlight

- Chapter intro: [`27_MULTI-AGENT_SYSTEM_ORCHESTRATION/README.md`](27_MULTI-AGENT_SYSTEM_ORCHESTRATION/README.md)  
- Lab **PROJECT_1**: [`project_1.md`](27_MULTI-AGENT_SYSTEM_ORCHESTRATION/PROJECT_1/project_1.md) — manager calls research → coding → review  
- Entry: [`main.py`](27_MULTI-AGENT_SYSTEM_ORCHESTRATION/PROJECT_1/main.py) (`python main.py`)  
- Builds on: [`18_AI_AGENTS_INTRO/`](18_AI_AGENTS_INTRO/) · [`6_AGENTS_AND_TOOLS/agents_and_tools.md`](6_AGENTS_AND_TOOLS/agents_and_tools.md)

### Topic 28 highlight

- Chapter intro: [`1_introduction_and_building_blocks_of_langgraph.md`](28_LANGGRAPH/1_introduction_and_building_blocks_of_langgraph.md) — why control flow, framework / Studio / Platform, nodes · edges · state · `compile()`  
- Lab **PROJECT_1**: [`test_langgraph_graph.md`](28_LANGGRAPH/PROJECT_1_TEST_LANGGRAPH/test_langgraph_graph.md) — one-node graph + `add_messages` + Gradio (`python TEST_LANGGRAPH_GRAPH.py`)  
- Lab **PROJECT_2**: [`gradio_gpt_chat_langgraph.md`](28_LANGGRAPH/PROJECT_2_TEST_LANGGRAPH/gradio_gpt_chat_langgraph.md) — same graph; `ChatOpenAI` in node (`python GRADIO_GPT_CHAT_LANGGRAPH.py`)  
- Related (LangChain track): [`13_LANGCHAIN/4_langchain_vs_langgraph.md`](13_LANGCHAIN/4_langchain_vs_langgraph.md)  
- Builds on: [`13_LANGCHAIN/`](13_LANGCHAIN/) · [`18_AI_AGENTS_INTRO/`](18_AI_AGENTS_INTRO/) · [`20_MCP_AGENT_LOOP/`](20_MCP_AGENT_LOOP/) · [`27_MULTI-AGENT_SYSTEM_ORCHESTRATION/`](27_MULTI-AGENT_SYSTEM_ORCHESTRATION/)

### Topic 29 highlight

- Chapter index: [`29_LANGSMITH/README.md`](29_LANGSMITH/README.md)  
- **29.1:** [`1_introduction_to_langsmith.md`](29_LANGSMITH/1_introduction_to_langsmith.md) — what LangSmith is, tracing, RAG eval metrics, vs Langfuse/OTel  
- **29.2:** [`2_langchain_langgraph_and_langsmith_together.md`](29_LANGSMITH/2_langchain_langgraph_and_langsmith_together.md) — §70 trio: build / orchestrate / observe  
- **29.3:** [`3_why_the_langsmith_platform_and_when_to_use_it.md`](29_LANGSMITH/3_why_the_langsmith_platform_and_when_to_use_it.md) — [langsmith.com](https://langsmith.com), agentic RAG traces, when you need it  
- Script (WIP): [`LANGCHAIN_LANGGRAPH_LANGSMITH.py`](29_LANGSMITH/LANGCHAIN_LANGGRAPH_LANGSMITH.py)  
- Builds on: [`25_AI_Observability_and_LLMOps/`](25_AI_Observability_and_LLMOps/) · [`28_LANGGRAPH/`](28_LANGGRAPH/) · [`13_LANGCHAIN/`](13_LANGCHAIN/)

### Extra notes

- [`OpenAI_API_vs_ChatGPT_subscription.md`](OpenAI_API_vs_ChatGPT_subscription.md) — API billing vs ChatGPT plans  
- [`Ollama_install_linux.md`](Ollama_install_linux.md) — install and run Ollama on Linux  
- [`3_LLMs/LLM_comparison_overview.md`](3_LLMs/LLM_comparison_overview.md) — closed vs open model families (from remote)  

## Run (this laptop)

```bash
source ~/miniforge3/bin/activate
conda activate my-proj
cd /home/soudas/PERSONAL/AI_LEARNING/AI_LEARNING
```

Keep secrets in `.env` at this repo root (`OPENAI_API_KEY=<your_openai_api_key_here>`). It is gitignored.

Topics **18** and **27** also read `OPENAI_MODEL` (e.g. `gpt-4.1-nano`) from `.env` for chat completions.
