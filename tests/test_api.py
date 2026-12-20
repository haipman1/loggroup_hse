import zipfile
from io import BytesIO

from fastapi.testclient import TestClient

from loggroup.api import app


def test_api_analysis_and_comparison_workflows(tmp_path, monkeypatch):
    from loggroup import api
    from loggroup.repository import FileRepository

    monkeypatch.setattr(api, "repository", FileRepository(tmp_path / "store"))
    client = TestClient(app)
    assert client.get("/health").json()["status"] == "ok"

    first = "2026-12-17T10:00:00Z ERROR Connection timeout for user 1\n"
    second = (
        "2026-12-17T10:00:00Z ERROR Connection timeout for user 2\n"
        "2026-12-17T10:01:00Z ERROR HTTP status 500 for /orders/2\n"
    )
    run_a = client.post(
        "/api/v1/runs",
        files={"file": ("first.log", first, "text/plain")},
        data={"format": "text", "period": "hour"},
    )
    run_b = client.post(
        "/api/v1/runs",
        files={"file": ("second.log", second, "text/plain")},
        data={"format": "text", "period": "hour"},
    )
    assert run_a.status_code == 201
    assert run_b.status_code == 201
    run_id_a = run_a.json()["run_id"]
    run_id_b = run_b.json()["run_id"]
    report = client.get(f"/api/v1/runs/{run_id_a}/report")
    assert report.status_code == 200
    assert report.headers["content-type"] == "application/zip"
    with zipfile.ZipFile(BytesIO(report.content)) as archive:
        assert "diagnostics.csv" in archive.namelist()

    comparison = client.post(
        "/api/v1/comparisons",
        json={"baseline_run_id": run_id_a, "candidate_run_id": run_id_b},
    )
    assert comparison.status_code == 201
    assert comparison.json()["summary"]["NEW"] == 1


def test_api_rejects_invalid_period():
    client = TestClient(app)
    response = client.post(
        "/api/v1/runs",
        files={"file": ("sample.log", "2026-12-17T10:00:00Z ERROR x\n", "text/plain")},
        data={"format": "text", "period": "minute"},
    )
    assert response.status_code == 422


def test_api_deletes_temporary_upload_after_success(tmp_path, monkeypatch):
    from loggroup import api
    from loggroup.repository import FileRepository

    repo = FileRepository(tmp_path / "store")
    monkeypatch.setattr(api, "repository", repo)
    response = TestClient(app).post(
        "/api/v1/runs",
        files={"file": ("sample.log", "2026-12-17T10:00:00Z ERROR sample\n", "text/plain")},
        data={"format": "text", "period": "hour"},
    )
    assert response.status_code == 201
    assert list(repo.tmp_dir.iterdir()) == []
