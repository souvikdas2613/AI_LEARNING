# SOMA AI carbon footprint — LLM tokens and CO₂e

**SOMA AI (official):** [https://somaai.earth/](https://somaai.earth/)

Chapter notes for **Souvik’s** AI learning journey (folder `24_SOMA_AI_CARBON_FOOTPRINT`).

Estimate **kg CO₂e** from **API token usage** using **SAEF** (SOMA AI Emission Factors) — same “receipt” idea as tokens → approximate **cost**, but for climate impact (with clear assumptions).

Related earlier chapters:

- Tokens — [`3_LLMs_and_TOKENS/`](../3_LLMs_and_TOKENS/)
- Side-by-side LLM + carbon lab — [`LLM_Model_Evaluation_Carbon_Footprint/`](./LLM_Model_Evaluation_Carbon_Footprint/) (`.py` + [`LLM_Model_Evaluation_carbon_footprint.md`](./LLM_Model_Evaluation_Carbon_Footprint/LLM_Model_Evaluation_carbon_footprint.md))

---

## Read order

| # | File | Topic |
|---|------|--------|
| 1 | [`1_what_is_soma_ai_carbon_footprint.md`](./1_what_is_soma_ai_carbon_footprint.md) | Basics — CO₂e, SAEF, formula, RAG scope, energy-aware RAG experiment idea |
| — | [`LLM_Model_Evaluation_Carbon_Footprint/`](./LLM_Model_Evaluation_Carbon_Footprint/) | Lab doc: [flow / SAEF](./LLM_Model_Evaluation_Carbon_Footprint/LLM_Model_Evaluation_carbon_footprint.md#program-flow--how-the-script-runs-topic-24) · [code reference](./LLM_Model_Evaluation_Carbon_Footprint/LLM_Model_Evaluation_carbon_footprint.md#code-reference--read-the-py-with-notes) |

---

## External references (official)

| Resource | URL |
|----------|-----|
| LLM token → CO₂e how-to (formula) | [somaai.earth — LLM token CO₂e formula](https://somaai.earth/ai-footprint/how-to/llm-token-co2e-formula) |
| SAEF dataset (cite by DOI) | [10.5281/zenodo.20443585](https://doi.org/10.5281/zenodo.20443585) |
| Python package (optional) | `pip install saef` — [PyPI: saef](https://pypi.org/project/saef/) |