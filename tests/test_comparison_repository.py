from loggroup.analysis import analyze_file
from loggroup.comparison import compare_groups
from loggroup.repository import FileRepository, RepositoryError


def _group(fingerprint, count, template):
    return {"fingerprint": fingerprint, "count": count, "level": "ERROR", "template": template}


def test_comparison_classifies_group_changes():
    summary, rows = compare_groups(
        [_group("same", 5, "same"), _group("gone", 2, "gone"), _group("down", 8, "down")],
        [_group("same", 5, "same"), _group("new", 3, "new"), _group("down", 4, "down")],
    )
    statuses = {row["fingerprint"]: row["status"] for row in rows}
    assert statuses == {"down": "DECREASED", "gone": "RESOLVED", "new": "NEW", "same": "UNCHANGED"}
    assert summary["NEW"] == 1
    assert summary["RESOLVED"] == 1


def test_repository_saves_and_compares_runs(tmp_path):
    path_a = tmp_path / "a.log"
    path_b = tmp_path / "b.log"
    path_a.write_text("2026-12-17T10:00:00Z ERROR Connection timeout for user 1\n", encoding="utf-8")
    path_b.write_text(
        "2026-12-17T10:00:00Z ERROR Connection timeout for user 2\n"
        "2026-12-17T10:01:00Z ERROR HTTP status 500 for /orders/2\n",
        encoding="utf-8",
    )
    repo = FileRepository(tmp_path / "store")
    run_a = repo.save_run(analyze_file(path_a, fmt="text"), "a.log", "text")
    run_b = repo.save_run(analyze_file(path_b, fmt="text"), "b.log", "text")
    comparison = repo.save_comparison(run_a["run_id"], run_b["run_id"])
    assert comparison["summary"]["NEW"] == 1
    assert repo.get_run(run_a["run_id"])["source_name"] == "a.log"
    assert (repo.comparison_directory(comparison["comparison_id"]) / "comparison.html").is_file()


def test_repository_rejects_path_traversal(tmp_path):
    repo = FileRepository(tmp_path / "store")
    try:
        repo.get_run("../../etc/passwd")
    except RepositoryError as exc:
        assert "invalid" in str(exc)
    else:
        raise AssertionError("invalid id must be rejected")
