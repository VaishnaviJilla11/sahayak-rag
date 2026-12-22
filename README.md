# Sahayak RAG

Sahayak is an offline-first Telugu/English policy and scholarship assistant. It retrieves evidence from a small local corpus and returns extractive answers with source, section, page, and chunk citations.

## Features

- Hybrid-ready BM25 retrieval design with an offline extractive fallback
- Page-level and chunk-level citations
- Abstention for questions without enough evidence
- Reproducible golden-question evaluation
- FastAPI endpoints and OpenAPI documentation
- No API key or paid model required for the demo

## Stack

- Python 3.9+
- FastAPI
- Uvicorn
- SQLite-free local JSON corpus

This is deliberately a small demo corpus. It should not be presented as a real eligibility or legal advisory system.

## Local setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e ".[dev]"
uvicorn app:app --reload
```

Open:

- Health: http://127.0.0.1:8000/health
- API docs: http://127.0.0.1:8000/docs
- Evaluation: http://127.0.0.1:8000/evaluation

## Example

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"What documents are needed to apply?"}'
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Evaluation

The golden set reports `recall_at_3`, abstained answers, and answerable questions. The included corpus is intentionally small, so benchmark numbers demonstrate the evaluation pipeline only and must not be extrapolated to production documents.

## Limitations

- Extractive answers are sentence selection, not a generative language model.
- The retrieval index is rebuilt in memory.
- Telugu corpus coverage is not sufficient for a production service.
