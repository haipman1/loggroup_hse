from __future__ import annotations

import json
import sys
from pathlib import Path

REQUIRED_MODULES = {
    "analysis.py": 80.0,
    "normalization.py": 80.0,
    "comparison.py": 80.0,
    "evaluation.py": 80.0,
    "generator.py": 80.0,
    "reporting.py": 80.0,
}


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python scripts/check_business_coverage.py coverage.json", file=sys.stderr)
        return 2
    payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    by_name = {Path(path).name: details["summary"]["percent_covered"] for path, details in payload["files"].items()}
    failed = False
    for module, threshold in REQUIRED_MODULES.items():
        actual = by_name.get(module)
        if actual is None:
            print(f"MISSING {module}: no coverage data")
            failed = True
        elif actual < threshold:
            print(f"FAIL {module}: {actual:.2f}% < {threshold:.2f}%")
            failed = True
        else:
            print(f"PASS {module}: {actual:.2f}% >= {threshold:.2f}%")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
