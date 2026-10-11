# Retrieval evaluation

ManualAI includes an API-based retrieval evaluation runner at `backend/scripts/evaluate_retrieval.py`.

## Benchmark format

Create a JSON Lines file where each row contains a manually reviewed question and the chunk IDs known to contain evidence for its answer:

```json
{"id":"printer-reset-01","query":"How do I reset the printer?","relevant_chunk_ids":[12,18],"top_k":5}
{"id":"filter-clean-02","query":"How often should I clean the filter?","relevant_chunk_ids":[31],"top_k":5}
```

The chunk IDs above are illustrative format examples only, not a benchmark for the current database. Replace them with real chunk IDs and manually confirm relevance. Keep a benchmark tied to the exact manual corpus/version that it evaluates. Include unanswerable questions in a separate answer-grounding evaluation; they do not have relevant chunk IDs for this retrieval-only metric.

## Run

Start ManualAI and ensure the target corpus is already ingested. For protected production routes, set the API key in the shell environment:

```bash
# PowerShell
$env:API_KEY = "your-local-api-key"
$env:MANUALAI_BASE_URL = "http://localhost:8000"
uv run python backend/scripts/evaluate_retrieval.py --dataset path/to/benchmark.jsonl --output reports/retrieval-evaluation.json
```

```bash
# Bash
export API_KEY="your-local-api-key"
export MANUALAI_BASE_URL="http://localhost:8000"
uv run python backend/scripts/evaluate_retrieval.py --dataset path/to/benchmark.jsonl --output reports/retrieval-evaluation.json
```

The runner reports mean Recall@K, mean reciprocal rank (MRR), hit rate, mean latency, per-case retrieved chunk IDs, and API errors. It uses the API's returned citations as the retrieval result, so it measures the citations exposed by the current RAG API, not a separate hidden retriever interface.

## Interpretation and limitations

- Retrieval metrics are only meaningful when relevance labels are reviewed and the corpus remains fixed.
- Save the dataset version, corpus/manual IDs, embedding model, retrieval settings, and code revision with each report.
- The runner records environment-provided embedding/backend labels. Ensure these reflect the running server configuration.
- API answer text, groundedness, citation precision, unsupported claims, and refusal on unanswerable questions require separate evaluation. This script does not measure them.
- Do not compare runs made against different manual corpora as if they were a controlled retrieval experiment.
- The evaluation dataset must use manuals and data that you have permission to process and retain. Keep PM209's image-based dataset separate from ordinary PDF manual ingestion unless a separate importer is deliberately implemented.
