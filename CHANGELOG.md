# Changelog

## 0.1.0 — initial implementation

- Added TEXT and JSONL parsers with a shared event model.
- Added deterministic normalization and grouping by `(level, normalized_message)`.
- Added group statistics, time buckets and CSV/HTML report generation.
- Added reproducible synthetic log generation and pairwise quality evaluation.
- Added local REST API, CLI and file-based run repository.
- Added run-to-run comparison as a proposed scope extension; supervisor approval is pending.
- Added Docker Compose, CI/CD workflow drafts, architecture and acceptance documentation.

### 21.12.2026 — упрощение и повторная проверка

- Вынесены правила замены идентификаторов из тела нормализации; предотвращена ошибка на редких Unicode-символах.
- Объединена логика диагностики и унифицировано отображение имени файла.
- Повторены тесты, проверка CLI и API, benchmark и эксперимент.
