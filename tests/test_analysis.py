import json

from loggroup.analysis import analyze_file
from loggroup.reporting import write_analysis_report


def test_analysis_groups_dynamic_values_and_keeps_levels_separate(tmp_path):
    path = tmp_path / "sample.log"
    path.write_text(
        "2026-12-17T10:05:00Z ERROR Connection timeout for user 847\n"
        "2026-12-17T10:00:00Z ERROR Connection timeout for user 125\n"
        "2026-12-17T10:07:00Z INFO User 125 authenticated\n"
        "2026-12-17T11:02:00Z CRITICAL Connection timeout for user 392\n"
        "bad line\n\n",
        encoding="utf-8",
    )
    result = analyze_file(path, fmt="text", period="hour")
    assert result.summary.total_lines == 6
    assert result.summary.parsed_records == 4
    assert result.summary.error_records == 3
    assert result.summary.filtered_records == 1
    assert result.summary.malformed_records == 2
    assert result.summary.blank_lines == 1
    assert result.diagnostics[0]["line_number"] == 5
    assert "expected" in result.diagnostics[0]["reason"]
    assert result.summary.groups_count == 2
    error_group = next(group for group in result.groups if group["level"] == "ERROR")
    assert error_group["count"] == 2
    assert error_group["first_seen"].startswith("2026-12-17T10:00:00")
    assert error_group["last_seen"].startswith("2026-12-17T10:05:00")


def test_jsonl_analysis_and_report_export(tmp_path):
    path = tmp_path / "sample.jsonl"
    path.write_text(
        json.dumps({"timestamp": "2026-12-17T10:00:00Z", "level": "ERROR", "message": "HTTP 404 /orders/12"}) + "\n",
        encoding="utf-8",
    )
    result = analyze_file(path, fmt="auto")
    output = write_analysis_report(result, tmp_path / "out")
    assert (output / "groups.csv").is_file()
    assert (output / "timeline.csv").is_file()
    assert (output / "report.html").is_file()
    assert (output / "summary.json").is_file()
    assert (output / "diagnostics.csv").is_file()
    assert "HTTP 404" in (output / "report.html").read_text(encoding="utf-8")


def test_html_report_escapes_untrusted_log_text(tmp_path):
    path = tmp_path / "x.log"
    path.write_text("2026-12-17T10:00:00Z ERROR <script>alert(1)</script>\n", encoding="utf-8")
    result = analyze_file(path, fmt="text")
    output = write_analysis_report(result, tmp_path / "out")
    html = (output / "report.html").read_text(encoding="utf-8")
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html


def test_html_report_contains_time_series_chart(tmp_path):
    path = tmp_path / "timeline.log"
    path.write_text(
        "2026-12-17T10:00:00Z ERROR Connection timeout for user 1\n"
        "2026-12-17T11:00:00Z ERROR Connection timeout for user 2\n",
        encoding="utf-8",
    )
    result = analyze_file(path, fmt="text", period="hour")
    output = write_analysis_report(result, tmp_path / "timeline-report")
    report = (output / "report.html").read_text(encoding="utf-8")
    assert "Динамика ошибок по времени" in report
    assert 'aria-label="Динамика ошибок по времени"' in report


def test_day_period_and_zero_examples(tmp_path):
    path = tmp_path / "day.log"
    path.write_text(
        "2026-12-17T10:15:00Z ERROR failed for user 1\n2026-12-17T23:15:00Z ERROR failed for user 2\n",
        encoding="utf-8",
    )
    result = analyze_file(path, fmt="text", period="day", max_examples=0)
    assert len(result.timeline) == 1
    assert result.timeline[0]["count"] == 2
    assert result.groups[0]["examples"] == []


def test_diagnostics_are_bounded_for_large_invalid_input(tmp_path):
    path = tmp_path / "invalid.log"
    path.write_text("not a valid log line\n" * 1002, encoding="utf-8")
    result = analyze_file(path, fmt="text")
    assert result.summary.malformed_records == 1002
    assert len(result.diagnostics) == 1000
    assert result.summary.diagnostics_truncated == 2


def test_time_boundaries_source_and_unprocessed(tmp_path, monkeypatch):
    import loggroup.analysis as analysis

    path = tmp_path / "app.log"
    path.write_text(
        "2026-12-18T02:59:59+03:00 ERROR failed user 1\n"
        "2026-12-18T03:00:00+03:00 ERROR failed user 2\n"
        "2026-12-18T03:01:00 ERROR missing timezone\n"
        "2026-12-18T03:02:00Z ERROR invalid normalizer\n",
        encoding="utf-8",
    )
    original = analysis.normalize_message

    def normalize(message):
        if message == "invalid normalizer":
            raise ValueError("test failure")
        return original(message)

    monkeypatch.setattr(analysis, "normalize_message", normalize)
    result = analysis.analyze_file(path, period="day")
    assert result.groups[0]["source_files"] == ["app.log"]
    assert result.groups[0]["count"] == 2
    assert result.summary.valid_error_unprocessed == 1
    assert result.summary.malformed_records == 1
    assert result.summary.grouped_records + result.summary.valid_error_unprocessed == result.summary.error_records
    assert len(result.timeline) == 2
    assert result.timeline[0]["interval_end"] == "2026-12-18T00:00:00+00:00"
    assert result.timeline[1]["interval_start"] == "2026-12-18T00:00:00+00:00"
    assert all(row["source_file"] == "app.log" for row in result.diagnostics)
    uploaded = analysis.analyze_file(path, period="day", filename="folder/upload.log")
    assert uploaded.groups[0]["source_files"] == ["upload.log"]
    assert all(row["source_file"] == "upload.log" for row in uploaded.diagnostics)


def test_empty_file_and_bad_utf8(tmp_path):
    path = tmp_path / "empty.log"
    path.write_text("", encoding="utf-8")
    assert analyze_file(path).summary.total_lines == 0
    path.write_bytes(b"2026-12-17T10:00:00Z ERROR bad \xff\n")
    assert analyze_file(path).summary.malformed_records == 1
