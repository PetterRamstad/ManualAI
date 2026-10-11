from app.evaluation import mean_reciprocal_rank, recall_at_k, reciprocal_rank


def test_reciprocal_rank_finds_first_relevant_result() -> None:
    assert reciprocal_rank([10, 20, 30], {20, 40}) == 0.5


def test_reciprocal_rank_returns_zero_without_match() -> None:
    assert reciprocal_rank([10, 20], {30}) == 0.0


def test_recall_at_k_counts_relevant_items() -> None:
    assert recall_at_k([1, 2, 3], {2, 3, 4}, 3) == 2 / 3


def test_mean_reciprocal_rank() -> None:
    assert mean_reciprocal_rank(
        ([1, 2], [3, 4]),
        ({2}, {5}),
    ) == 0.25
