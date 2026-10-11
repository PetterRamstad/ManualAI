from collections.abc import Iterable, Sequence


def reciprocal_rank(retrieved_ids: Sequence[int], relevant_ids: set[int]) -> float:
    for rank, item_id in enumerate(retrieved_ids, start=1):
        if item_id in relevant_ids:
            return 1.0 / rank
    return 0.0


def mean_reciprocal_rank(
    retrieved_runs: Iterable[Sequence[int]],
    relevant_runs: Iterable[set[int]],
) -> float:
    scores = [
        reciprocal_rank(retrieved, relevant)
        for retrieved, relevant in zip(
            retrieved_runs,
            relevant_runs,
            strict=True,
        )
    ]
    return sum(scores) / len(scores) if scores else 0.0


def recall_at_k(
    retrieved_ids: Sequence[int],
    relevant_ids: set[int],
    k: int,
) -> float:
    if not relevant_ids:
        return 0.0
    retrieved = set(retrieved_ids[:k])
    return len(retrieved & relevant_ids) / len(relevant_ids)
