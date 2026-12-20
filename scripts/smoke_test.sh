#!/usr/bin/env bash
set -euo pipefail
BASE_URL="${1:-http://127.0.0.1:8000}"
ARTIFACT_DIR="${ARTIFACT_DIR:-artifacts/smoke}"
mkdir -p "$ARTIFACT_DIR"

curl --fail --silent "$BASE_URL/health" > "$ARTIFACT_DIR/health.json"
grep -q '"status":"ok"' "$ARTIFACT_DIR/health.json"

curl --fail --silent -X POST "$BASE_URL/api/v1/runs" \
  -F 'file=@examples/demo.log' -F 'format=text' -F 'period=hour' \
  > "$ARTIFACT_DIR/run-baseline.json"
first_id="$(python -c 'import json,sys; print(json.load(sys.stdin)["run_id"])' < "$ARTIFACT_DIR/run-baseline.json")"

curl --fail --silent -X POST "$BASE_URL/api/v1/runs" \
  -F 'file=@examples/demo.jsonl' -F 'format=jsonl' -F 'period=hour' \
  > "$ARTIFACT_DIR/run-candidate.json"
second_id="$(python -c 'import json,sys; print(json.load(sys.stdin)["run_id"])' < "$ARTIFACT_DIR/run-candidate.json")"

curl --fail --silent -X POST "$BASE_URL/api/v1/comparisons" \
  -H 'Content-Type: application/json' \
  -d "{\"baseline_run_id\":\"$first_id\",\"candidate_run_id\":\"$second_id\"}" \
  > "$ARTIFACT_DIR/comparison.json"
comparison_id="$(python -c 'import json,sys; print(json.load(sys.stdin)["comparison_id"])' < "$ARTIFACT_DIR/comparison.json")"
curl --fail --silent "$BASE_URL/api/v1/runs/$first_id/report" -o "$ARTIFACT_DIR/run-report.zip"
curl --fail --silent "$BASE_URL/api/v1/comparisons/$comparison_id/report" -o "$ARTIFACT_DIR/comparison-report.zip"
printf '%s\n' "API smoke test passed; run IDs: $first_id, $second_id; comparison: $comparison_id"
