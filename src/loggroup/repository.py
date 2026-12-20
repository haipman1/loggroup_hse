from __future__ import annotations

import csv
import json
import shutil
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from loggroup.comparison import compare_groups
from loggroup.models import AnalysisResult
from loggroup.reporting import write_analysis_report, write_comparison_report


class RepositoryError(Exception):
    """Raised when a saved run or comparison cannot be accessed."""


class FileRepository:
    """Atomic file-based storage for analysis runs and comparisons; no database required."""

    def __init__(self, root: str | Path):
        self.root = Path(root)
        self.runs_dir = self.root / "runs"
        self.comparisons_dir = self.root / "comparisons"
        self.tmp_dir = self.root / "tmp"
        for directory in (self.runs_dir, self.comparisons_dir, self.tmp_dir):
            directory.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _validate_id(value: str) -> str:
        try:
            return str(uuid.UUID(value))
        except (ValueError, TypeError, AttributeError) as exc:
            raise RepositoryError("invalid resource id") from exc

    def save_run(
        self,
        result: AnalysisResult,
        source_name: str,
        input_format: str,
    ) -> dict[str, Any]:
        run_id = str(uuid.uuid4())
        staging = self.tmp_dir / f"run-{run_id}"
        final = self.runs_dir / run_id
        staging.mkdir(parents=True, exist_ok=False)
        try:
            write_analysis_report(result, staging, title=f"Отчёт LogGroup — {Path(source_name).name}")
            manifest = {
                "run_id": run_id,
                "created_at": datetime.now(UTC).isoformat(),
                "source_name": Path(source_name).name,
                "format": input_format,
                "period": result.period,
                "levels": list(result.levels),
                "summary": result.summary.to_dict(),
                "artifacts": ["groups.csv", "timeline.csv", "diagnostics.csv", "summary.json", "report.html"],
            }
            (staging / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
            staging.replace(final)
        except Exception:
            shutil.rmtree(staging, ignore_errors=True)
            raise
        return manifest

    def get_run(self, run_id: str) -> dict[str, Any]:
        safe_id = self._validate_id(run_id)
        path = self.runs_dir / safe_id / "manifest.json"
        if not path.is_file():
            raise RepositoryError("analysis run not found")
        return json.loads(path.read_text(encoding="utf-8"))

    def get_run_groups(self, run_id: str) -> list[dict[str, Any]]:
        safe_id = self._validate_id(run_id)
        path = self.runs_dir / safe_id / "groups.csv"
        if not path.is_file():
            raise RepositoryError("analysis groups not found")
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        for row in rows:
            row["count"] = int(row["count"])
            row["examples"] = json.loads(row.get("examples") or "[]")
        return rows

    def run_directory(self, run_id: str) -> Path:
        safe_id = self._validate_id(run_id)
        path = self.runs_dir / safe_id
        if not path.is_dir():
            raise RepositoryError("analysis run not found")
        return path

    def save_comparison(self, baseline_id: str, candidate_id: str) -> dict[str, Any]:
        baseline_manifest = self.get_run(baseline_id)
        candidate_manifest = self.get_run(candidate_id)
        summary, rows = compare_groups(self.get_run_groups(baseline_id), self.get_run_groups(candidate_id))
        comparison_id = str(uuid.uuid4())
        staging = self.tmp_dir / f"comparison-{comparison_id}"
        final = self.comparisons_dir / comparison_id
        staging.mkdir(parents=True, exist_ok=False)
        try:
            write_comparison_report(summary, rows, staging)
            manifest = {
                "comparison_id": comparison_id,
                "created_at": datetime.now(UTC).isoformat(),
                "baseline_run_id": baseline_manifest["run_id"],
                "candidate_run_id": candidate_manifest["run_id"],
                "summary": summary,
                "artifacts": ["comparison.csv", "comparison.html", "summary.json"],
            }
            (staging / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
            staging.replace(final)
        except Exception:
            shutil.rmtree(staging, ignore_errors=True)
            raise
        return manifest

    def get_comparison(self, comparison_id: str) -> dict[str, Any]:
        safe_id = self._validate_id(comparison_id)
        path = self.comparisons_dir / safe_id / "manifest.json"
        if not path.is_file():
            raise RepositoryError("comparison not found")
        return json.loads(path.read_text(encoding="utf-8"))

    def comparison_directory(self, comparison_id: str) -> Path:
        safe_id = self._validate_id(comparison_id)
        path = self.comparisons_dir / safe_id
        if not path.is_dir():
            raise RepositoryError("comparison not found")
        return path
