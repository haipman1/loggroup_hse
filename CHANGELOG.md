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

### 21.12.2026 — проверка поставки

- Удалена конфигурация Dependabot и вспомогательные команды для упрощения репозитория.
- Исправлена версия Trivy Action; базовый образ заменён на Python 3.12 Alpine с обновлением системных пакетов.
- CI и CD успешно выполнены для контрольной сборки; ссылки и идентификатор образа сохранены.
- Добавлена проверка возврата к предыдущему проверенному образу и восстановления отчётов на временном стенде. Результат фиксируется после выполнения.
- Прикладной код не изменён.

### Упрощение документации

- Сведён индекс КТ и описание вклада в README. Убраны вспомогательные материалы защиты, копии и предыдущие логи; первоначальные доказательства доступны по тегу v1.0.0. Код приложения и проверки не изменены.
