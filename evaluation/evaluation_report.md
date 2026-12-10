# Evaluation Report

This report measures retrieval quality and answer quality on `evaluation/dataset.json` using the bundled synthetic documents.

## Methodology

- **Retrieval:** `evaluation/evaluate_retrieval.py` runs team-scoped search for each question and measures Precision@1 and MRR against expected `document_id`.
- **Answers:** `evaluation/evaluate_answers.py` runs the LangGraph agent with `LLM_PROVIDER=extractive` (deterministic, no paid API) and checks answer substrings and primary citation document IDs.

Run locally after ingestion:

```bash
python scripts/ingest_documents.py
python evaluation/evaluate_retrieval.py
python evaluation/evaluate_answers.py
```

## Results

See generated files:

- `evaluation/retrieval_metrics.json`
- `evaluation/answer_metrics.json`

Re-run the scripts after ingestion to refresh measured values. Do not edit metrics by hand.