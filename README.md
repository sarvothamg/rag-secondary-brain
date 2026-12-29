# Secondary Brain — Retrieval Prototype

SQLite-backed lexical retrieval with source IDs and evidence excerpts. Retrieval baseline only: no vector embeddings, generative LLM, or full RAG integration.

## Run locally

Python 3.11+; standard library only.

```bash
python demo.py examples/fictional_input.json
python -m unittest discover -s tests -v
```

Fictional data only. This is a personal lab prototype, not a production integration. Extracted from the previously tested shared personal automation lab; see [source portfolio](https://github.com/sarvothamg/cloud-infrastructure-automation/tree/main/personal_ai_labs).

## Optional semantic RAG runtime

`semantic_rag.py` persists normalized real embedding vectors in SQLite and uses exact cosine retrieval, not a specialized approximate vector database. `live_smoke.py` uses MiniLM embeddings and FLAN-T5-small generation on CPU or CUDA, with fictional source notes, source IDs and a tested no-evidence path. The original lexical mode remains unchanged. Nine local unit tests pass (the new six use deterministic fixtures). Actual model execution passed on CPU in [GitHub Actions run 52625810337](https://github.com/sarvothamg/rag-secondary-brain/actions/runs/52625810337) on 2026-12-29; the log reports 384-dimensional MiniLM vectors, source RECOVERY, answer `four hours`, and `REAL SEMANTIC RAG: PASSED`. This is one synthetic grounded-answer smoke test, not broad answer quality evaluation. No hosted inference APIs or private data. Small-model generation is not a guarantee of factual accuracy.

Run in an isolated personal Python environment with `torch`, `transformers>=4.48,<5`, `sentencepiece`, `safetensors`: `python live_smoke.py`. The CI uses CPU PyTorch. Model weights are downloaded from Hugging Face.
