# Матрица трассируемости

| Требование | Компонент | Тест / доказательство | Статус на 21.12.2026 |
|---|---|---|---|
| US-001 / AC-001 | `parsers.py`, `analysis.py`, `reporting.py`, CLI | `test_analysis_groups_dynamic_values_and_keeps_levels_separate`, `test_jsonl_analysis_and_report_export` | PASS — локально |
| US-001 / AC-002 | `parsers.py` | `test_jsonl_parser_reads_required_fields`, `test_jsonl_analysis_and_report_export` | PASS — локально |
| US-001 / AC-003 | `normalization.py`, `analysis.py` | `test_dynamic_user_and_ip_values_are_normalized` | PASS — локально |
| US-001 / AC-004 | `normalization.py` | `test_http_codes_and_operation_names_are_preserved` | PASS — локально |
| US-001 / AC-005 | `parsers.py`, `analysis.py` | `test_analysis_groups_dynamic_values_and_keeps_levels_separate` | PASS — локально |
| US-001 / AC-006 | `analysis.py` | `test_analysis_groups_dynamic_values_and_keeps_levels_separate` | PASS — локально |
| US-002 / AC-007..009 | `analysis.py`, `reporting.py` | `test_analysis.py` | PARTIAL — базовые сценарии; граничные временные интервалы расширить |
| US-003 / AC-010..013 | `comparison.py`, `repository.py`, `api.py` | `test_comparison_repository.py`, `test_api.py` | PASS — локально |
| US-004 / AC-014..016 | `generator.py`, `evaluation.py` | `test_evaluation.py` | PARTIAL — базовый generator/evaluator; benchmark 10k/100k/1M есть; независимую holdout-выборку расширить |
| NFR-001 | `benchmark.py`, `analysis.py` | benchmark CSV | PARTIAL — измерения 10k/100k/1M зафиксированы в benchmark-results.md |
| NFR-002 | tests + CI | pytest-cov | PASS — [локальные проверки и CI](../quality/evidence/github-2026-12-21.md) |
| NFR-005 | `api.py`, `repository.py`, `compose.yaml` | API tests, security tests | PASS — тесты безопасности, Bandit, pip-audit, Gitleaks и Trivy в CI; независимое ревью не проводилось |
| NFR-008 | Dockerfile, compose, README | [CI/CD](../quality/evidence/github-2026-12-21.md) | PARTIAL — контейнерный smoke прошёл; независимый Compose-запуск не зафиксирован |

Статусы не означают приёмку преподавателем. PASS относится только к названному доказательству. SHA и результаты CI/CD указаны в [протоколе](../quality/evidence/github-2026-12-21.md).
