from __future__ import annotations

import os
import tempfile
import zipfile
from io import BytesIO
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from loggroup.analysis import analyze_file
from loggroup.parsers import detect_format
from loggroup.repository import FileRepository, RepositoryError

MAX_UPLOAD_BYTES = int(os.getenv("LOGGROUP_MAX_UPLOAD_BYTES", str(25 * 1024 * 1024)))
DATA_DIR = Path(os.getenv("LOGGROUP_DATA_DIR", ".data"))
repository = FileRepository(DATA_DIR)
app = FastAPI(
    title="LogGroup API",
    version="0.1.0",
    description="Локальный сервис детерминированной группировки повторяющихся ошибок в логах.",
)


class CompareRequest(BaseModel):
    baseline_run_id: str = Field(min_length=36, max_length=36)
    candidate_run_id: str = Field(min_length=36, max_length=36)


@app.get("/health", tags=["service"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "loggroup"}


def _zip_directory(directory: Path) -> BytesIO:
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(directory.iterdir()):
            if path.is_file():
                archive.write(path, arcname=path.name)
    buffer.seek(0)
    return buffer


@app.post("/api/v1/runs", status_code=201, tags=["analysis"])
def create_run(
    file: Annotated[UploadFile, File(description="TEXT log or JSON Lines file")],
    format: Annotated[str, Form()] = "auto",
    period: Annotated[str, Form()] = "hour",
    levels: Annotated[str, Form()] = "ERROR,CRITICAL,FATAL",
) -> dict[str, object]:
    if period not in {"hour", "day"}:
        raise HTTPException(status_code=422, detail="period must be 'hour' or 'day'")
    if format not in {"auto", "text", "jsonl"}:
        raise HTTPException(status_code=422, detail="format must be auto, text or jsonl")
    selected_levels = tuple(part.strip().upper() for part in levels.split(",") if part.strip())
    if not selected_levels:
        raise HTTPException(status_code=422, detail="at least one error level is required")

    suffix = Path(file.filename or "upload.log").suffix or ".log"
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(mode="wb", suffix=suffix, dir=repository.tmp_dir, delete=False) as temp_file:
            temp_path = Path(temp_file.name)
            total = 0
            while chunk := file.file.read(1024 * 1024):
                total += len(chunk)
                if total > MAX_UPLOAD_BYTES:
                    raise HTTPException(status_code=413, detail="uploaded file exceeds configured size limit")
                temp_file.write(chunk)
        selected_format = detect_format(temp_path, format, file.filename)
        result = analyze_file(
            temp_path,
            fmt=selected_format,
            period=period,
            levels=selected_levels,
            filename=file.filename,
        )
        manifest = repository.save_run(result, file.filename or "upload.log", selected_format)
        return {
            "run_id": manifest["run_id"],
            "created_at": manifest["created_at"],
            "summary": manifest["summary"],
            "report_url": f"/api/v1/runs/{manifest['run_id']}/report",
            "details_url": f"/api/v1/runs/{manifest['run_id']}",
        }
    except HTTPException:
        raise
    except (ValueError, OSError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
        file.file.close()


@app.get("/api/v1/runs/{run_id}", tags=["analysis"])
def get_run(run_id: str) -> dict[str, object]:
    try:
        return repository.get_run(run_id)
    except RepositoryError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/v1/runs/{run_id}/report", tags=["analysis"])
def download_run_report(run_id: str) -> StreamingResponse:
    try:
        directory = repository.run_directory(run_id)
    except RepositoryError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return StreamingResponse(
        _zip_directory(directory),
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="loggroup-{run_id}.zip"'},
    )


@app.post("/api/v1/comparisons", status_code=201, tags=["comparison"])
def create_comparison(payload: CompareRequest) -> dict[str, object]:
    try:
        manifest = repository.save_comparison(payload.baseline_run_id, payload.candidate_run_id)
    except RepositoryError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {
        "comparison_id": manifest["comparison_id"],
        "summary": manifest["summary"],
        "report_url": f"/api/v1/comparisons/{manifest['comparison_id']}/report",
        "details_url": f"/api/v1/comparisons/{manifest['comparison_id']}",
    }


@app.get("/api/v1/comparisons/{comparison_id}", tags=["comparison"])
def get_comparison(comparison_id: str) -> dict[str, object]:
    try:
        return repository.get_comparison(comparison_id)
    except RepositoryError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/v1/comparisons/{comparison_id}/report", tags=["comparison"])
def download_comparison_report(comparison_id: str) -> StreamingResponse:
    try:
        directory = repository.comparison_directory(comparison_id)
    except RepositoryError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return StreamingResponse(
        _zip_directory(directory),
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="loggroup-comparison-{comparison_id}.zip"'},
    )
