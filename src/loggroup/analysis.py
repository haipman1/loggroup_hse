from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from loggroup.models import AnalysisResult, AnalysisSummary, GroupAggregate
from loggroup.normalization import group_fingerprint, normalize_message
from loggroup.parsers import detect_format, iter_parse_results

DEFAULT_LEVELS = ("ERROR", "CRITICAL", "FATAL")
MAX_DIAGNOSTICS = 1000


def _bucket(timestamp: datetime, period: str) -> datetime:
    if period == "hour":
        return timestamp.replace(minute=0, second=0, microsecond=0)
    if period == "day":
        return timestamp.replace(hour=0, minute=0, second=0, microsecond=0)
    raise ValueError("period must be 'hour' or 'day'")


def analyze_file(
    path: str | Path,
    fmt: str = "auto",
    period: str = "hour",
    levels: tuple[str, ...] = DEFAULT_LEVELS,
    max_examples: int = 3,
    filename: str | None = None,
) -> AnalysisResult:
    if period not in {"hour", "day"}:
        raise ValueError("period must be 'hour' or 'day'")
    if max_examples < 0:
        raise ValueError("max_examples must be non-negative")
    normalized_levels = tuple(sorted({level.strip().upper() for level in levels if level.strip()}))
    if not normalized_levels:
        raise ValueError("at least one error level must be selected")
    selected_format = detect_format(path, fmt, filename)
    source_name = Path(filename or path).name
    bucket_duration = timedelta(hours=1) if period == "hour" else timedelta(days=1)

    counters: dict[str, int] = defaultdict(int)
    groups: dict[str, GroupAggregate] = {}
    timeline: dict[tuple[str, datetime], int] = defaultdict(int)
    diagnostics: list[dict[str, Any]] = []

    def record_diagnostic(line_number: int, status: str, reason: str) -> None:
        if len(diagnostics) >= MAX_DIAGNOSTICS:
            counters["diagnostics_truncated"] += 1
            return
        diagnostics.append(
            {
                "source_file": source_name,
                "line_number": line_number,
                "status": status,
                "reason": reason,
            }
        )

    for outcome in iter_parse_results(path, selected_format):
        counters["total_lines"] += 1
        if outcome.status == "blank":
            counters["blank_lines"] += 1
        if outcome.status == "malformed" or outcome.event is None:
            counters["malformed_records"] += 1
            record_diagnostic(outcome.line_number, "malformed", outcome.reason or "record could not be parsed")
            continue

        event = outcome.event
        counters["parsed_records"] += 1
        if event.level not in normalized_levels:
            counters["filtered_records"] += 1
            continue

        counters["error_records"] += 1
        try:
            template = normalize_message(event.message)
            fingerprint = group_fingerprint(event.level, template)
        except (ValueError, UnicodeError) as exc:
            counters["valid_error_unprocessed"] += 1
            record_diagnostic(outcome.line_number, "unprocessed", str(exc))
            continue
        aggregate = groups.get(fingerprint)
        if aggregate is None:
            aggregate = GroupAggregate(
                fingerprint=fingerprint,
                group_id=f"G-{fingerprint[:12]}",
                level=event.level,
                template=template,
            )
            groups[fingerprint] = aggregate
        aggregate.add(event, max_examples=max_examples)
        if filename:
            aggregate.source_files.discard(event.source_file)
            aggregate.source_files.add(source_name)
        timeline[(fingerprint, _bucket(event.timestamp, period))] += 1
        counters["grouped_records"] += 1

    group_rows = [group.to_dict() for group in groups.values()]
    group_rows.sort(key=lambda row: (-row["count"], row["level"], row["template"]))
    timeline_rows: list[dict[str, Any]] = []
    for (fingerprint, bucket), count in timeline.items():
        group = groups[fingerprint]
        timeline_rows.append(
            {
                "group_id": group.group_id,
                "fingerprint": fingerprint,
                "level": group.level,
                "template": group.template,
                "bucket_start": bucket.isoformat(),
                "interval_start": bucket.isoformat(),
                "interval_end": (bucket + bucket_duration).isoformat(),
                "period": period,
                "count": count,
            }
        )
    timeline_rows.sort(key=lambda row: (row["bucket_start"], row["group_id"]))

    summary = AnalysisSummary(
        total_lines=counters["total_lines"],
        parsed_records=counters["parsed_records"],
        error_records=counters["error_records"],
        filtered_records=counters["filtered_records"],
        malformed_records=counters["malformed_records"],
        blank_lines=counters["blank_lines"],
        diagnostics_truncated=counters["diagnostics_truncated"],
        grouped_records=counters["grouped_records"],
        valid_error_unprocessed=counters["valid_error_unprocessed"],
        groups_count=len(group_rows),
    )
    return AnalysisResult(
        summary=summary,
        groups=group_rows,
        timeline=timeline_rows,
        diagnostics=diagnostics,
        period=period,
        levels=normalized_levels,
    )
