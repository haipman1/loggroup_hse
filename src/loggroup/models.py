from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any


@dataclass(frozen=True, slots=True)
class Event:
    timestamp: datetime
    level: str
    message: str
    source_file: str
    line_number: int
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class ParseOutcome:
    line_number: int
    status: str
    event: Event | None = None
    reason: str | None = None


@dataclass(slots=True)
class GroupAggregate:
    fingerprint: str
    group_id: str
    level: str
    template: str
    count: int = 0
    first_seen: datetime | None = None
    last_seen: datetime | None = None
    examples: list[str] = field(default_factory=list)
    source_files: set[str] = field(default_factory=set)

    def add(self, event: Event, max_examples: int = 3) -> None:
        self.count += 1
        self.source_files.add(event.source_file)
        if self.first_seen is None or event.timestamp < self.first_seen:
            self.first_seen = event.timestamp
        if self.last_seen is None or event.timestamp > self.last_seen:
            self.last_seen = event.timestamp
        if event.message not in self.examples and len(self.examples) < max_examples:
            self.examples.append(event.message)

    def to_dict(self) -> dict[str, Any]:
        return {
            "group_id": self.group_id,
            "fingerprint": self.fingerprint,
            "level": self.level,
            "template": self.template,
            "normalized_template": self.template,
            "source_files": sorted(self.source_files),
            "count": self.count,
            "first_seen": self.first_seen.isoformat() if self.first_seen else None,
            "last_seen": self.last_seen.isoformat() if self.last_seen else None,
            "examples": list(self.examples),
        }


@dataclass(frozen=True, slots=True)
class AnalysisSummary:
    total_lines: int
    parsed_records: int
    error_records: int
    filtered_records: int
    malformed_records: int
    blank_lines: int
    diagnostics_truncated: int
    grouped_records: int
    valid_error_unprocessed: int
    groups_count: int

    def to_dict(self) -> dict[str, int]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class AnalysisResult:
    summary: AnalysisSummary
    groups: list[dict[str, Any]]
    timeline: list[dict[str, Any]]
    diagnostics: list[dict[str, Any]]
    period: str
    levels: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class PairwiseMetrics:
    tp: int
    fp: int
    fn: int
    precision: float
    recall: float
    f1: float

    def to_dict(self) -> dict[str, int | float]:
        return asdict(self)
