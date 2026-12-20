"""Reproduce the two local scenarios with the bundled artificial examples."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from loggroup.analysis import analyze_file  # noqa: E402
from loggroup.reporting import write_analysis_report  # noqa: E402
from loggroup.repository import FileRepository  # noqa: E402


def main() -> None:
    output = ROOT / "demo-output"
    repository = FileRepository(output / "store")
    runs = []
    for name, fmt, folder in [("demo.log", "text", "text"), ("demo.jsonl", "jsonl", "jsonl")]:
        result = analyze_file(ROOT / "examples" / name, fmt)
        write_analysis_report(result, output / folder, title=f"LogGroup: {name}")
        runs.append(repository.save_run(result, name, fmt))
        print(f"{name}: {json.dumps(result.summary.to_dict(), ensure_ascii=False)}")
    comparison = repository.save_comparison(runs[0]["run_id"], runs[1]["run_id"])
    print("Сравнение:", json.dumps(comparison["summary"], ensure_ascii=False))
    print("Отчёт:", output / "text" / "report.html")
    print("Сравнение:", repository.comparison_directory(comparison["comparison_id"]) / "comparison.html")


if __name__ == "__main__":
    main()
