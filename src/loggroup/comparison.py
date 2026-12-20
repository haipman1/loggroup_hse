from __future__ import annotations

from collections import Counter
from typing import Any


def compare_groups(
    baseline_groups: list[dict[str, Any]], candidate_groups: list[dict[str, Any]]
) -> tuple[dict[str, int], list[dict[str, Any]]]:
    """Compare stable template fingerprints between two completed analysis runs."""
    baseline = {row["fingerprint"]: row for row in baseline_groups}
    candidate = {row["fingerprint"]: row for row in candidate_groups}
    statuses: Counter[str] = Counter()
    rows: list[dict[str, Any]] = []
    for fingerprint in sorted(set(baseline) | set(candidate)):
        before = baseline.get(fingerprint)
        after = candidate.get(fingerprint)
        before_count = int(before["count"]) if before else 0
        after_count = int(after["count"]) if after else 0
        if before_count == 0:
            status = "NEW"
        elif after_count == 0:
            status = "RESOLVED"
        elif after_count > before_count:
            status = "INCREASED"
        elif after_count < before_count:
            status = "DECREASED"
        else:
            status = "UNCHANGED"
        statuses[status] += 1
        source = after if after is not None else before
        assert source is not None
        rows.append(
            {
                "fingerprint": fingerprint,
                "level": str(source["level"]),
                "template": str(source["template"]),
                "baseline_count": before_count,
                "candidate_count": after_count,
                "delta": after_count - before_count,
                "status": status,
            }
        )
    rows.sort(key=lambda row: (row["status"], -abs(row["delta"]), row["template"]))
    summary = {key: statuses.get(key, 0) for key in ("NEW", "RESOLVED", "INCREASED", "DECREASED", "UNCHANGED")}
    summary["total_groups"] = len(rows)
    return summary, rows
