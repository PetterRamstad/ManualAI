"""Evaluate citation retrieval against a hand-reviewed JSONL benchmark.

Each JSONL row must contain:
  {"id": "case-1", "query": "...", "relevant_chunk_ids": [12, 14], "top_k": 5}

Chunk IDs must come from the target ManualAI corpus. Do not use generated IDs
or an unreviewed benchmark as evidence of retrieval quality.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx


def load_cases(path: Path) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            case = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc
        if not isinstance(case, dict):
            raise ValueError(f"Line {line_number} must be a JSON object.")
        if not isinstance(case.get("query"), str) or not case["query"].strip():
            raise ValueError(f"Line {line_number} requires a non-empty query.")
        relevant = case.get("relevant_chunk_ids")
        if not isinstance(relevant, list) or not relevant:
            raise ValueError(
                f"Line {line_number} requires non-empty relevant_chunk_ids."
            )
        if any(not isinstance(item, int) for item in relevant):
            raise ValueError(f"Line {line_number} chunk IDs must be integers.")
        case.setdefault("id", f"line-{line_number}")
        case.setdefault("top_k", 5)
        if not isinstance(case["top_k"], int) or case["top_k"] < 1:
            raise ValueError(f"Line {line_number} top_k must be a positive integer.")
        cases.append(case)
    if not cases:
        raise ValueError("The benchmark contains no cases.")
    return cases


def evaluate_case(
    client: httpx.Client,
    case: dict[str, Any],
    candidate_k: int,
) -> dict[str, Any]:
    top_k = case["top_k"]
    started = time.perf_counter()
    try:
        response = client.post(
            "/api/v1/rag/query",
            json={
                "query": case["query"],
                "top_k": top_k,
                "candidate_k": max(candidate_k, top_k),
            },
        )
        latency_ms = (time.perf_counter() - started) * 1000
        response.raise_for_status()
        payload = response.json()
        citations = payload.get("citations", [])
        retrieved = [citation.get("chunk_id") for citation in citations]
        relevant = set(case["relevant_chunk_ids"])
        relevant_ranks = [
            rank
            for rank, chunk_id in enumerate(retrieved, start=1)
            if chunk_id in relevant
        ]
        hits = len(set(retrieved) & relevant)
        return {
            "id": case["id"],
            "status": "ok",
            "latency_ms": round(latency_ms, 2),
            "top_k": top_k,
            "relevant_count": len(relevant),
            "retrieved_chunk_ids": retrieved,
            "recall_at_k": round(hits / len(relevant), 6),
            "hit_rate_at_k": int(hits > 0),
            "reciprocal_rank": round(1 / min(relevant_ranks), 6)
            if relevant_ranks
            else 0.0,
            "citation_count": len(citations),
        }
    except (httpx.HTTPError, ValueError, TypeError, KeyError) as exc:
        return {
            "id": case["id"],
            "status": "error",
            "latency_ms": round((time.perf_counter() - started) * 1000, 2),
            "error": str(exc),
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("retrieval-evaluation.json"))
    parser.add_argument("--base-url", default=os.getenv("MANUALAI_BASE_URL", "http://localhost:8000"))
    parser.add_argument("--candidate-k", type=int, default=30)
    args = parser.parse_args()

    if args.candidate_k < 1:
        parser.error("--candidate-k must be a positive integer.")

    cases = load_cases(args.dataset)
    headers = {}
    api_key = os.getenv("API_KEY")
    if api_key:
        headers["X-API-Key"] = api_key

    details = []
    with httpx.Client(
        base_url=args.base_url.rstrip("/"),
        headers=headers,
        timeout=90.0,
    ) as client:
        for case in cases:
            details.append(evaluate_case(client, case, args.candidate_k))

    successful = [item for item in details if item["status"] == "ok"]
    errors = len(details) - len(successful)
    report: dict[str, Any] = {
        "generated_at": datetime.now(UTC).isoformat(),
        "dataset": str(args.dataset),
        "base_url": args.base_url,
        "embedding_model": os.getenv("EMBEDDING_MODEL_NAME", "unknown"),
        "retrieval_backend": os.getenv("RETRIEVAL_BACKEND", "sqlite"),
        "candidate_k": args.candidate_k,
        "case_count": len(details),
        "successful_case_count": len(successful),
        "error_count": errors,
        "metrics": {
            "mean_recall_at_k": round(
                statistics.mean(item["recall_at_k"] for item in successful), 6
            ) if successful else None,
            "mean_reciprocal_rank": round(
                statistics.mean(item["reciprocal_rank"] for item in successful), 6
            ) if successful else None,
            "hit_rate_at_k": round(
                statistics.mean(item["hit_rate_at_k"] for item in successful), 6
            ) if successful else None,
            "mean_latency_ms": round(
                statistics.mean(item["latency_ms"] for item in successful), 2
            ) if successful else None,
        },
        "results": details,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({key: value for key, value in report.items() if key != "results"}, indent=2))
    print(f"Detailed report written to {args.output}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
