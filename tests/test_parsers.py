from datetime import UTC

from loggroup.parsers import parse_jsonl_line, parse_text_line


def test_text_parser_normalizes_timezone_and_fields():
    event = parse_text_line(
        "2026-12-17T10:15:00+03:00 ERROR Connection timeout for user 42",
        "app.log",
        7,
    )
    assert event.level == "ERROR"
    assert event.message == "Connection timeout for user 42"
    assert event.line_number == 7
    assert event.timestamp.hour == 7
    assert event.timestamp.tzinfo == UTC


def test_text_parser_rejects_naive_timestamp():
    import pytest

    with pytest.raises(ValueError):
        parse_text_line("2026-12-17 10:15:00 INFO started", "app.log", 1)


def test_jsonl_parser_reads_required_fields():
    event = parse_jsonl_line(
        '{"timestamp":"2026-12-17T10:00:00Z","level":"critical","message":"failed"}',
        "app.jsonl",
        2,
    )
    assert event.level == "CRITICAL"
    assert event.message == "failed"


def test_jsonl_parser_rejects_missing_fields():
    try:
        parse_jsonl_line('{"level":"ERROR","message":"x"}', "app.jsonl", 1)
    except ValueError as exc:
        assert "timestamp" in str(exc)
    else:
        raise AssertionError("missing timestamp must be rejected")


def test_jsonl_iterator_reports_malformed_and_blank_lines(tmp_path):
    from loggroup.parsers import iter_parse_results

    path = tmp_path / "broken.jsonl"
    path.write_text(
        '{"timestamp":\n\n{"timestamp":"2026-12-17T10:00:00Z","level":"ERROR","message":"x"}\n', encoding="utf-8"
    )
    outcomes = list(iter_parse_results(path, "jsonl"))
    assert [item.status for item in outcomes] == ["malformed", "blank", "parsed"]


def test_jsonl_rejects_naive_timestamp_and_preserves_metadata():
    import pytest

    with pytest.raises(ValueError, match="timezone"):
        parse_jsonl_line('{"timestamp":"2026-12-17T10:00:00","level":"ERROR","message":"x"}', "app.jsonl", 1)
    event = parse_jsonl_line(
        '{"timestamp":"2026-12-17T10:00:00Z","level":"ERROR","message":"x","service":"orders"}', "app.jsonl", 2
    )
    assert event.metadata == {"service": "orders"}
