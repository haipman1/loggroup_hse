# Стратегия тестирования

## Уровни

1. **Unit:** timestamp parsing, TEXT/JSONL parsing, normalization rules, fingerprints, grouping, pairwise metrics, comparison statuses.
2. **Integration:** file-to-report pipeline, generator-to-evaluator, repository persistence and cleanup.
3. **API E2E:** upload -> run ID -> download report; two runs -> comparison -> report.
4. **Acceptance:** сценарии AT-001... в `docs/acceptance/psi.md`.
5. **Performance:** 10k, 100k, 1M строк; фиксировать Python, OS, CPU/RAM, seed, elapsed time, peak Python heap.

## Обязательные контрпримеры

- HTTP 404 и 500 не объединяются.
- ERROR и CRITICAL не объединяются.
- Cache read и cache write не объединяются.
- Динамические user/order IDs, UUID и IPv4 маскируются только в известных контекстах.
- Произвольные числа не заменяются.

## Метрики качества

Для каждой пары целевых событий сравнивается решение «в одной группе / в разных группах». Используются TP, FP, FN и pairwise Precision, Recall, F1. Для эффективности вычисления выполняются по размерам пересечений кластеров, без O(n²) перебора пар.

При нулевом знаменателе Precision/Recall принимаются равными 0.0; политика записывается в отчёт. Повреждённые строки без подтверждённой эталонной принадлежности исключаются из метрик группировки, но считаются отдельно; причина и номер строки сохраняются в `diagnostics.csv` (первые 1000 записей). Валидная целевая ошибка, не дошедшая до группировки, получает singleton-предсказание.


## Security checks in CI

- `bandit -r src/loggroup -lll` — Python SAST, high-severity findings block the pipeline.
- `pip-audit` — dependency vulnerability audit.
- `gitleaks` — secret scanning of repository history/diff.
- Trivy — OS and library vulnerability scan of the container image; CRITICAL/HIGH findings with a fix available block publication.

A finding is triaged with applicability evidence; checks are not disabled to obtain a green pipeline.
