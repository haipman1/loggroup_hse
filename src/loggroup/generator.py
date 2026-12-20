from __future__ import annotations

import csv
import json
import random
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

ERROR_SCENARIOS = (
    ("connection_timeout", "ERROR"),
    ("http_404", "ERROR"),
    ("http_500", "ERROR"),
    ("cache_read_failed", "ERROR"),
    ("cache_write_failed", "ERROR"),
    ("connection_timeout_critical", "CRITICAL"),
    ("database_unavailable", "FATAL"),
)


def _make_record(index: int, rng: random.Random, base: datetime) -> tuple[dict[str, str], str, bool, bool]:
    choice = rng.randrange(100)
    timestamp = base + timedelta(seconds=rng.randrange(0, 48 * 3600))
    if choice < 12:
        level, message, label, target = "INFO", f"User {rng.randint(1, 999999)} authenticated", "", False
    elif choice < 18:
        level, message, label, target = "WARNING", f"Retrying request_id={rng.randint(1, 999999)}", "", False
    elif choice == 18:
        level, label, target = "ERROR", "file_open_failed", True
        message = f"Failed to open file /var/data/tenant-{rng.randint(1, 999999)}/report.csv"
    elif choice == 19:
        level, label, target = "ERROR", "request_operation_failed", True
        message = f"request_id={rng.getrandbits(32):08x} operation failed"
    else:
        label, level = rng.choice(ERROR_SCENARIOS)
        if label.startswith("connection_timeout"):
            # Concentrate a subset of timeouts into a known hourly spike.
            if index % 3 == 0:
                timestamp = base + timedelta(hours=12, seconds=rng.randrange(3600))
            message = (
                f"Connection timeout for user {rng.randint(1, 999999)} "
                f"at {rng.choice(['10.1.2.3', '192.0.2.14', '198.51.100.8'])} "
                f"request {uuid.UUID(int=rng.getrandbits(128))}"
            )
            if label.endswith("critical"):
                level = "CRITICAL"
        elif label == "http_404":
            message = f"HTTP status 404 for /orders/{rng.randint(1, 999999)}"
        elif label == "http_500":
            message = f"HTTP status 500 for /orders/{rng.randint(1, 999999)}"
        elif label == "cache_read_failed":
            message = f"Cache read failed for key_id={rng.randint(1, 999999)}"
        elif label == "cache_write_failed":
            message = f"Cache write failed for key_id={rng.randint(1, 999999)}"
        else:
            message = f"Database connection unavailable for cluster_id={rng.randint(1, 999)}"
        target = True
    record = {"timestamp": timestamp.isoformat(), "level": level, "message": message}
    return record, label, target, True


def generate_dataset(
    output_dir: str | Path,
    records: int = 1000,
    seed: int = 42,
    fmt: str = "both",
    corrupt_every: int = 97,
) -> dict[str, str | int]:
    if records <= 0:
        raise ValueError("records must be positive")
    if fmt not in {"text", "jsonl", "both"}:
        raise ValueError("format must be text, jsonl or both")
    target = Path(output_dir)
    target.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    base = datetime(2026, 12, 1, tzinfo=UTC)
    formats = ("text", "jsonl") if fmt == "both" else (fmt,)
    paths: dict[str, Path] = {}
    handles = {}
    writers = {}
    for item in formats:
        path = target / ("sample.log" if item == "text" else "sample.jsonl")
        label_path = target / ("labels.log.csv" if item == "text" else "labels.jsonl.csv")
        paths[item] = path
        handles[item] = path.open("w", encoding="utf-8", newline="")
        label_handle = label_path.open("w", encoding="utf-8-sig", newline="")
        writer = csv.DictWriter(label_handle, fieldnames=["line_number", "true_label", "is_target", "valid_record"])
        writer.writeheader()
        writers[item] = (writer, label_handle)
    try:
        for index in range(1, records + 1):
            record, label, is_target, valid = _make_record(index, rng, base)
            corrupted = corrupt_every > 0 and index % corrupt_every == 0
            if corrupted:
                line_text = "not-a-valid-log-record" if "text" in formats else "{invalid-json"
                line_json = "{invalid-json"
            else:
                line_text = f"{record['timestamp']} {record['level']} {record['message']}"
                line_json = json.dumps(record, ensure_ascii=False)
            for item in formats:
                line = line_text if item == "text" else line_json
                handles[item].write(line + "\n")
                writer, label_handle = writers[item]
                writer.writerow(
                    {
                        "line_number": index,
                        "true_label": label if is_target and not corrupted else "",
                        "is_target": str(is_target and not corrupted).lower(),
                        "valid_record": str(valid and not corrupted).lower(),
                    }
                )
    finally:
        for handle in handles.values():
            handle.close()
        for _, handle in writers.values():
            handle.close()
    result: dict[str, str | int] = {"records": records, "seed": seed}
    for item, path in paths.items():
        result[f"{item}_path"] = str(path)
        result[f"{item}_labels"] = str(target / ("labels.log.csv" if item == "text" else "labels.jsonl.csv"))
    return result
