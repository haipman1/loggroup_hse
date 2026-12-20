import json
import sys

from loggroup.benchmark import run_benchmarks
from loggroup.cli import main


def test_cli_analyze_creates_report(tmp_path, monkeypatch, capsys):
    source = tmp_path / "input.log"
    source.write_text("2026-12-17T10:00:00Z ERROR failed for user 12\n", encoding="utf-8")
    output = tmp_path / "report"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "loggroup",
            "analyze",
            str(source),
            "--format",
            "text",
            "--output",
            str(output),
            "--save-run",
            "--store",
            str(tmp_path / "store"),
        ],
    )
    main()
    assert (output / "groups.csv").exists()
    assert (output / "report.html").exists()
    result = json.loads(capsys.readouterr().out)
    assert result["run_id"]


def test_cli_generate_and_evaluate(tmp_path, monkeypatch):
    generated = tmp_path / "generated"
    monkeypatch.setattr(
        sys,
        "argv",
        ["loggroup", "generate", "--output", str(generated), "--records", "80", "--format", "text"],
    )
    main()
    result_path = tmp_path / "evaluation.json"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "loggroup",
            "evaluate",
            str(generated / "sample.log"),
            "--labels",
            str(generated / "labels.log.csv"),
            "--format",
            "text",
            "--output",
            str(result_path),
        ],
    )
    main()
    result = json.loads(result_path.read_text(encoding="utf-8"))
    assert result["valid_target_errors"] > 0


def test_benchmark_records_runtime_and_peak_memory(tmp_path):
    results = run_benchmarks(tmp_path / "bench", sizes=[200], seed=5)
    assert results[0]["records"] == 200
    assert results[0]["elapsed_seconds"] > 0
    assert results[0]["peak_memory_bytes"] > 0


def test_cli_compare_saved_runs(tmp_path, monkeypatch, capsys):
    from loggroup.analysis import analyze_file
    from loggroup.repository import FileRepository

    store = tmp_path / "store"
    first_path = tmp_path / "first.log"
    second_path = tmp_path / "second.log"
    first_path.write_text("2026-12-17T10:00:00Z ERROR first failure\n", encoding="utf-8")
    second_path.write_text(
        "2026-12-17T10:00:00Z ERROR first failure\n2026-12-17T10:01:00Z ERROR second failure\n",
        encoding="utf-8",
    )
    repo = FileRepository(store)
    first = repo.save_run(analyze_file(first_path, fmt="text"), "first.log", "text")
    second = repo.save_run(analyze_file(second_path, fmt="text"), "second.log", "text")
    monkeypatch.setattr(
        sys,
        "argv",
        ["loggroup", "compare", first["run_id"], second["run_id"], "--store", str(store)],
    )
    main()
    output = json.loads(capsys.readouterr().out)
    assert output["summary"]["NEW"] == 1


def test_cli_benchmark_command_writes_csv(tmp_path, monkeypatch):
    output = tmp_path / "benchmark"
    monkeypatch.setattr(
        sys,
        "argv",
        ["loggroup", "benchmark", "--output", str(output), "--sizes", "50", "--seed", "2"],
    )
    main()
    assert (output / "benchmark.csv").is_file()
