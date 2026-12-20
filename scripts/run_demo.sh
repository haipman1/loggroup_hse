#!/usr/bin/env bash
set -euo pipefail

if [[ ! -d .venv ]]; then
  python3.12 -m venv .venv
fi

source .venv/bin/activate
python -m pip install -e .
loggroup analyze examples/demo.log --format text --period hour --output report --save-run
printf 'Open report/report.html in a browser.\n'
