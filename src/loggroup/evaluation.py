from __future__ import annotations

import csv
from collections import Counter
from collections.abc import Hashable, Sequence
from math import comb
from pathlib import Path

from loggroup.analysis import DEFAULT_LEVELS
from loggroup.models import PairwiseMetrics
from loggroup.normalization import normalize_message
from loggroup.parsers import detect_format, iter_parse_results


def pairwise_metrics(true_labels: Sequence[Hashable], predicted_labels: Sequence[Hashable]) -> PairwiseMetrics:
    if len(true_labels) != len(predicted_labels):
        raise ValueError("true_labels and predicted_labels must have equal length")
    true_counts: Counter[Hashable] = Counter(true_labels)
    predicted_counts: Counter[Hashable] = Counter(predicted_labels)
    intersections: Counter[tuple[Hashable, Hashable]] = Counter(zip(true_labels, predicted_labels, strict=True))
    tp = sum(comb(count, 2) for count in intersections.values() if count >= 2)
    predicted_pairs = sum(comb(count, 2) for count in predicted_counts.values() if count >= 2)
    true_pairs = sum(comb(count, 2) for count in true_counts.values() if count >= 2)
    fp = predicted_pairs - tp
    fn = true_pairs - tp
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return PairwiseMetrics(tp=tp, fp=fp, fn=fn, precision=precision, recall=recall, f1=f1)


def read_sidecar(path: str | Path) -> dict[int, dict[str, str]]:
    with Path(path).open("r", encoding="utf-8-sig", newline="") as stream:
        return {int(row["line_number"]): row for row in csv.DictReader(stream)}


def evaluate_file(
    input_path: str | Path,
    labels_path: str | Path,
    fmt: str = "auto",
    levels: tuple[str, ...] = DEFAULT_LEVELS,
) -> dict[str, object]:
    labels = read_sidecar(labels_path)
    selected_format = detect_format(input_path, fmt)
    selected_levels = {level.upper() for level in levels}
    true_labels: list[str] = []
    baseline_labels: list[str] = []
    normalized_labels: list[str] = []
    valid_targets = 0
    processed_targets = 0
    malformed = 0
    filtered = 0

    for outcome in iter_parse_results(input_path, selected_format):
        sidecar = labels.get(outcome.line_number)
        if sidecar is None:
            continue
        valid = sidecar["valid_record"].lower() == "true"
        is_target = sidecar["is_target"].lower() == "true"
        if not valid:
            if outcome.status == "malformed":
                malformed += 1
            continue
        if not is_target:
            if outcome.event is not None and outcome.event.level not in selected_levels:
                filtered += 1
            continue
        valid_targets += 1
        truth = sidecar["true_label"] or f"UNLABELED:{outcome.line_number}"
        true_labels.append(truth)
        if outcome.event is None or outcome.event.level not in selected_levels:
            singleton = f"UNPROCESSED:{outcome.line_number}"
            baseline_labels.append(singleton)
            normalized_labels.append(singleton)
            continue
        event = outcome.event
        baseline_labels.append(f"{event.level}\x1f{event.message}")
        try:
            template = normalize_message(event.message)
        except (ValueError, UnicodeError):
            normalized_labels.append(f"UNPROCESSED:{outcome.line_number}")
            continue
        processed_targets += 1
        normalized_labels.append(f"{event.level}\x1f{template}")

    baseline = pairwise_metrics(true_labels, baseline_labels)
    normalized = pairwise_metrics(true_labels, normalized_labels)
    return {
        "input_records": len(labels),
        "valid_target_errors": valid_targets,
        "processed_target_errors": processed_targets,
        "unprocessed_target_errors": valid_targets - processed_targets,
        "malformed_records_excluded": malformed,
        "filtered_records": filtered,
        "baseline": baseline.to_dict(),
        "normalized": normalized.to_dict(),
        "zero_denominator_policy": "0.0",
    }
