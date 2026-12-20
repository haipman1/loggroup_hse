from pathlib import Path

from loggroup.evaluation import evaluate_file, pairwise_metrics
from loggroup.generator import generate_dataset


def test_pairwise_metrics_exact_values():
    metrics = pairwise_metrics(["a", "a", "b", "b"], ["x", "x", "x", "x"])
    assert metrics.tp == 2
    assert metrics.fp == 4
    assert metrics.fn == 0
    assert metrics.precision == 1 / 3
    assert metrics.recall == 1.0
    assert metrics.f1 == 0.5


def test_pairwise_metrics_zero_denominator_policy():
    metrics = pairwise_metrics(["a", "b"], ["x", "y"])
    assert metrics.precision == 0.0
    assert metrics.recall == 0.0
    assert metrics.f1 == 0.0


def test_generator_and_evaluator_are_reproducible(tmp_path):
    generated = generate_dataset(tmp_path / "generated", records=300, seed=19, fmt="both", corrupt_every=41)
    result = evaluate_file(generated["text_path"], generated["text_labels"], fmt="text")
    assert result["valid_target_errors"] > 0
    assert result["processed_target_errors"] <= result["valid_target_errors"]
    assert result["malformed_records_excluded"] > 0
    assert result["normalized"]["f1"] >= result["baseline"]["f1"]


def test_evaluator_supports_jsonl(tmp_path):
    generated = generate_dataset(tmp_path / "generated", records=100, seed=4, fmt="jsonl")
    result = evaluate_file(generated["jsonl_path"], generated["jsonl_labels"], fmt="jsonl")
    assert result["processed_target_errors"] > 0


def test_generator_is_reproducible_for_same_seed(tmp_path):
    first = generate_dataset(tmp_path / "first", records=120, seed=77, fmt="both")
    second = generate_dataset(tmp_path / "second", records=120, seed=77, fmt="both")
    assert open(first["text_path"], encoding="utf-8").read() == open(second["text_path"], encoding="utf-8").read()
    first_labels = Path(first["text_labels"]).read_text(encoding="utf-8-sig")
    second_labels = Path(second["text_labels"]).read_text(encoding="utf-8-sig")
    assert first_labels == second_labels


def test_valid_target_record_not_parsed_is_counted_as_singleton(tmp_path):
    log_path = tmp_path / "partial.log"
    labels_path = tmp_path / "partial.csv"
    log_path.write_text(
        "2026-12-17T10:00:00Z ERROR Connection timeout for user 1\nthis line is not parseable\n",
        encoding="utf-8",
    )
    labels_path.write_text(
        "line_number,true_label,is_target,valid_record\n"
        "1,connection_timeout,true,true\n"
        "2,connection_timeout,true,true\n",
        encoding="utf-8",
    )
    result = evaluate_file(log_path, labels_path, fmt="text")
    assert result["valid_target_errors"] == 2
    assert result["processed_target_errors"] == 1
    assert result["unprocessed_target_errors"] == 1
    assert result["normalized"]["fn"] == 1


def test_pairwise_metrics_rejects_different_lengths():
    try:
        pairwise_metrics(["a"], [])
    except ValueError as exc:
        assert "equal length" in str(exc)
    else:
        raise AssertionError("different input lengths must be rejected")
