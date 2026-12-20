from fastapi.testclient import TestClient

from loggroup.api import app


def test_api_returns_404_for_unknown_run(tmp_path, monkeypatch):
    from loggroup import api
    from loggroup.repository import FileRepository

    monkeypatch.setattr(api, "repository", FileRepository(tmp_path / "store"))
    response = TestClient(app).get("/api/v1/runs/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404


def test_api_rejects_unknown_format(tmp_path, monkeypatch):
    from loggroup import api
    from loggroup.repository import FileRepository

    monkeypatch.setattr(api, "repository", FileRepository(tmp_path / "store"))
    response = TestClient(app).post(
        "/api/v1/runs",
        files={"file": ("sample.log", "2026-12-17T10:00:00Z ERROR x\n", "text/plain")},
        data={"format": "xml", "period": "hour"},
    )
    assert response.status_code == 422


def test_api_enforces_upload_size_limit_and_cleans_temp_file(tmp_path, monkeypatch):
    from loggroup import api
    from loggroup.repository import FileRepository

    repo = FileRepository(tmp_path / "store")
    monkeypatch.setattr(api, "repository", repo)
    monkeypatch.setattr(api, "MAX_UPLOAD_BYTES", 5)
    response = TestClient(app).post(
        "/api/v1/runs",
        files={"file": ("sample.log", "2026-12-17T10:00:00Z ERROR too long\n", "text/plain")},
        data={"format": "text", "period": "hour"},
    )
    assert response.status_code == 413
    assert list(repo.tmp_dir.iterdir()) == []
