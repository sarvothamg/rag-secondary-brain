# Secondary Brain — Retrieval Prototype

SQLite-backed lexical retrieval with source IDs and evidence excerpts. Retrieval baseline only: no vector embeddings, generative LLM, or full RAG integration.

## Run locally

Python 3.11+; standard library only.

```bash
python demo.py examples/fictional_input.json
python -m unittest discover -s tests -v
```

Fictional data only. This is a personal lab prototype, not a production integration. Extracted from the previously tested shared personal automation lab; see [source portfolio](https://github.com/sarvothamg/cloud-infrastructure-automation/tree/main/personal_ai_labs).
