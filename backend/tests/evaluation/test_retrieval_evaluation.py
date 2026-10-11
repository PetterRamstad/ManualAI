import json

import pytest

from backend.scripts.evaluate_retrieval import load_cases


def test_load_cases_reads_valid_jsonl(tmp_path) -> None:
    dataset = tmp_path / "benchmark.jsonl"
    dataset.write_text(
        json.dumps(
            {
                "id": "case-1",
                "query": "How do I reset it?",
                "relevant_chunk_ids": [12, 13],
                "top_k": 3,
            }
        )
        + "\n",
        encoding="utf-8",
    )

    cases = load_cases(dataset)

    assert len(cases) == 1
    assert cases[0]["relevant_chunk_ids"] == [12, 13]
    assert cases[0]["top_k"] == 3


def test_load_cases_rejects_empty_relevance_labels(tmp_path) -> None:
    dataset = tmp_path / "benchmark.jsonl"
    dataset.write_text(
        json.dumps({"query": "Question", "relevant_chunk_ids": []}),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="non-empty relevant_chunk_ids"):
        load_cases(dataset)


def test_load_cases_rejects_invalid_json(tmp_path) -> None:
    dataset = tmp_path / "benchmark.jsonl"
    dataset.write_text("{broken", encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid JSON on line 1"):
        load_cases(dataset)
