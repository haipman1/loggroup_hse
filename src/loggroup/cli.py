from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from loggroup.analysis import DEFAULT_LEVELS, analyze_file
from loggroup.benchmark import run_benchmarks
from loggroup.evaluation import evaluate_file
from loggroup.generator import generate_dataset
from loggroup.parsers import detect_format
from loggroup.reporting import write_analysis_report
from loggroup.repository import FileRepository


def _levels(value: str) -> tuple[str, ...]:
    levels = tuple(part.strip().upper() for part in value.split(",") if part.strip())
    if not levels:
        raise argparse.ArgumentTypeError("provide at least one level")
    return levels


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="loggroup", description="Группировка повторяющихся ошибок в журналах.")
    commands = parser.add_subparsers(dest="command", required=True)

    analyze = commands.add_parser("analyze", help="проанализировать лог и сформировать отчёт")
    analyze.add_argument("input", type=Path)
    analyze.add_argument("--format", choices=["auto", "text", "jsonl"], default="auto")
    analyze.add_argument("--period", choices=["hour", "day"], default="hour")
    analyze.add_argument("--levels", type=_levels, default=DEFAULT_LEVELS)
    analyze.add_argument("--error-level", action="append", help="целевой уровень (можно повторять)")
    analyze.add_argument("--output", type=Path, default=Path("report"))
    analyze.add_argument(
        "--save-run",
        action="store_true",
        help="сохранить запуск в file store для последующего сравнения",
    )
    analyze.add_argument("--store", type=Path, default=Path(".data"))

    generate = commands.add_parser("generate", help="создать воспроизводимый тестовый набор")
    generate.add_argument("--output", type=Path, default=Path("examples/generated"))
    generate.add_argument("--records", type=int, default=1000)
    generate.add_argument("--seed", type=int, default=42)
    generate.add_argument("--format", choices=["text", "jsonl", "both"], default="both")
    generate.add_argument("--corrupt-every", type=int, default=97)

    evaluate = commands.add_parser("evaluate", help="оценить качество группировки по sidecar-разметке")
    evaluate.add_argument("input", type=Path)
    evaluate.add_argument("--labels", type=Path, required=True)
    evaluate.add_argument("--format", choices=["auto", "text", "jsonl"], default="auto")
    evaluate.add_argument("--levels", type=_levels, default=DEFAULT_LEVELS)
    evaluate.add_argument("--output", type=Path, default=Path("evaluation.json"))

    compare = commands.add_parser("compare", help="сравнить две сохранённые версии анализа")
    compare.add_argument("baseline_run_id")
    compare.add_argument("candidate_run_id")
    compare.add_argument("--store", type=Path, default=Path(".data"))

    benchmark = commands.add_parser("benchmark", help="измерить время и пик памяти")
    benchmark.add_argument("--output", type=Path, default=Path("benchmarks"))
    benchmark.add_argument("--sizes", type=int, nargs="+", default=[10_000, 100_000])
    benchmark.add_argument("--seed", type=int, default=42)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.command == "analyze":
        result = analyze_file(
            args.input, args.format, args.period, tuple(args.error_level) if args.error_level else args.levels
        )
        write_analysis_report(result, args.output, title=f"Отчёт LogGroup — {args.input.name}")
        payload = {"summary": result.summary.to_dict(), "output": str(args.output)}
        if args.save_run:
            input_format = detect_format(args.input, args.format)
            manifest = FileRepository(args.store).save_run(result, args.input.name, input_format)
            payload["run_id"] = manifest["run_id"]
            payload["store"] = str(args.store)
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    elif args.command == "generate":
        generated = generate_dataset(args.output, args.records, args.seed, args.format, args.corrupt_every)
        print(json.dumps(generated, ensure_ascii=False, indent=2))
    elif args.command == "evaluate":
        evaluation = evaluate_file(args.input, args.labels, args.format, args.levels)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(evaluation, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(evaluation, ensure_ascii=False, indent=2))
    elif args.command == "compare":
        repo = FileRepository(args.store)
        manifest = repo.save_comparison(args.baseline_run_id, args.candidate_run_id)
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
    elif args.command == "benchmark":
        benchmarks = run_benchmarks(args.output, args.sizes, args.seed)
        args.output.mkdir(parents=True, exist_ok=True)
        with (args.output / "benchmark.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(benchmarks[0]) if benchmarks else [])
            if benchmarks:
                writer.writeheader()
                writer.writerows(benchmarks)
        print(json.dumps(benchmarks, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
