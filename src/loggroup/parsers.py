from __future__ import annotations

import json
import re
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path

from loggroup.models import Event, ParseOutcome

TEXT_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}"
    r"(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2}))\s+"
    r"(?P<level>[A-Za-z]+)\s+(?P<message>.*)$"
)
SUPPORTED_FORMATS = {"text", "jsonl"}


def parse_timestamp(value: object) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("timestamp must be a non-empty ISO-8601 string")
    normalized = value.strip().replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise ValueError("timestamp is not a valid ISO-8601 value") from exc
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include timezone")
    return parsed.astimezone(UTC)


def detect_format(path: str | Path, requested: str = "auto", filename: str | None = None) -> str:
    if requested != "auto":
        if requested not in SUPPORTED_FORMATS:
            raise ValueError(f"unsupported format: {requested}")
        return requested
    candidate = (filename or str(path)).lower()
    if candidate.endswith((".jsonl", ".ndjson")):
        return "jsonl"
    return "text"


def parse_text_line(line: str, source_file: str, line_number: int) -> Event:
    match = TEXT_PATTERN.match(line.rstrip("\r\n"))
    if not match:
        raise ValueError("expected '<ISO-8601 timestamp> <LEVEL> <message>'")
    message = match.group("message").strip()
    if not message:
        raise ValueError("message must not be empty")
    return Event(
        timestamp=parse_timestamp(match.group("timestamp")),
        level=match.group("level").upper(),
        message=message,
        source_file=source_file,
        line_number=line_number,
    )


def parse_jsonl_line(line: str, source_file: str, line_number: int) -> Event:
    try:
        payload = json.loads(line)
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON: {exc.msg}") from exc
    if not isinstance(payload, dict):
        raise ValueError("JSONL record must be an object")
    missing = [key for key in ("timestamp", "level", "message") if key not in payload]
    if missing:
        raise ValueError(f"missing required fields: {', '.join(missing)}")
    level = payload["level"]
    message = payload["message"]
    if not isinstance(level, str) or not level.strip():
        raise ValueError("level must be a non-empty string")
    if not isinstance(message, str) or not message.strip():
        raise ValueError("message must be a non-empty string")
    return Event(
        timestamp=parse_timestamp(payload["timestamp"]),
        level=level.upper().strip(),
        message=message.strip(),
        source_file=source_file,
        line_number=line_number,
        metadata={key: value for key, value in payload.items() if key not in {"timestamp", "level", "message"}},
    )


def iter_parse_results(path: str | Path, fmt: str) -> Iterator[ParseOutcome]:
    source = Path(path)
    if fmt not in SUPPORTED_FORMATS:
        raise ValueError(f"unsupported format: {fmt}")
    parser = parse_jsonl_line if fmt == "jsonl" else parse_text_line
    with source.open("r", encoding="utf-8-sig", errors="surrogateescape") as stream:
        for line_number, line in enumerate(stream, start=1):
            if any(0xDC80 <= ord(ch) <= 0xDCFF for ch in line):
                yield ParseOutcome(line_number=line_number, status="malformed", reason="invalid UTF-8")
                continue
            if not line.strip():
                yield ParseOutcome(line_number=line_number, status="blank", reason="empty line")
                continue
            try:
                event = parser(line, source.name, line_number)
            except ValueError as exc:
                yield ParseOutcome(line_number=line_number, status="malformed", reason=str(exc))
            else:
                yield ParseOutcome(line_number=line_number, status="parsed", event=event)
