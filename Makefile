.PHONY: install test lint format-check run demo

install:
	python -m pip install -e ".[dev]"

test:
	pytest --cov=loggroup --cov-report=term-missing

lint:
	ruff check .

format-check:
	ruff format --check .

run:
	uvicorn loggroup.api:app --reload --host 127.0.0.1 --port 8000

demo:
	python scripts/run_demo.py
