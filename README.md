# LogGroup

**Инструмент группировки повторяющихся ошибок в журналах приложений.**

LogGroup принимает локальные журналы в форматах TEXT и JSON Lines, выделяет записи заданных уровней, нормализует динамические фрагменты сообщений, группирует однотипные ошибки и формирует CSV/HTML-отчёты. Дополнительно сервис сравнивает два сохранённых анализа, чтобы показать новые, исчезнувшие и изменившиеся группы ошибок.

> Статус: работающий MVP; GitHub CI и CD успешно выполнены для контрольной сборки. Принятие контрольных точек преподавателем не подтверждено. Текущие проверки и ограничения перечислены в [`docs/quality/report.md`](docs/quality/report.md). Расширение исходного CLI-проекта локальным REST API и сценарием сравнения зафиксировано как изменение объёма; требуется подтверждение руководителя — [`docs/scope-change.md`](docs/scope-change.md).

## Что умеет проект

- Читает однострочные журналы TEXT и JSON Lines с полями `timestamp`, `level`, `message`.
- Приводит время к UTC; время без часового пояса считается повреждённой записью.
- По умолчанию анализирует уровни `ERROR`, `CRITICAL`, `FATAL`; остальные записи учитываются как отфильтрованные.
- Нормализует UUID, IPv4, идентификаторы пользователей/заказов/запросов и идентификаторы в известных URL-путях.
- Не заменяет произвольные числа: HTTP-коды `404` и `500`, имена операций `read`/`write` и уровень ошибки сохраняются.
- Группирует по паре `(level, normalized_message)`.
- Считает частоту, первое и последнее появление, примеры и распределение по часам/дням.
- Создаёт `groups.csv`, `timeline.csv`, `diagnostics.csv`, `summary.json` и `report.html`. Диагностика содержит номер строки и причину ошибки разбора; сохраняются первые 1000 причин, остальное учитывается счётчиком.
- Генерирует контрольные журналы с независимой sidecar-разметкой и оценивает попарные Precision, Recall и F1.
- Сравнивает два анализа по стабильному fingerprint шаблона.
- Предоставляет CLI и локальный REST API на общей прикладной логике.

## Быстрый запуск и демонстрация

Для CLI-демонстрации нужны только Python 3.12/3.13 и файлы проекта. Установка зависимостей, Docker и API не требуются.

    python3.12 scripts/demo.py
    open demo-output/text/report.html

На Windows: py -3.12 scripts/demo.py, затем откройте demo-output/text/report.html в браузере.

Для произвольного файла на macOS/Linux:

    PYTHONPATH=src python3.12 -m loggroup analyze examples/demo.log --format text --period hour --output report

API и Docker предусмотрены как дополнительный интерфейс для общего сервисного регламента.

## Установка для разработки (Windows)

Требуется Python 3.12 или 3.13. На macOS/Linux используйте `python3.12`, на Windows — `py -3.12`.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.lock -r requirements-dev.lock
python -m pip install -e ".[dev]"
```

Если PowerShell запрещает активацию окружения, можно запускать интерпретатор напрямую:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

### Анализ примера

```powershell
loggroup analyze examples\demo.log --format text --period hour --output report --save-run
```

Открой `report\report.html`. В каталоге также появятся `groups.csv`, `timeline.csv`, `diagnostics.csv` и `summary.json`.

### Генерация и оценка контрольного набора

```powershell
loggroup generate --output data\generated --records 10000 --seed 42 --format both
loggroup evaluate data\generated\sample.log --labels data\generated\labels.log.csv --format text --output data\evaluation.json
loggroup benchmark --output data\benchmarks --sizes 10000 100000 1000000 --seed 42
```

Генератор сохраняет эталонные метки отдельно от логов. Эталонные метки не передаются нормализатору или группировщику.

### Локальный API в Docker

```powershell
docker compose up --build -d
docker compose ps
```

- Swagger UI: http://127.0.0.1:8000/docs
- OpenAPI: http://127.0.0.1:8000/openapi.json
- Health: http://127.0.0.1:8000/health

Остановка:

```powershell
docker compose down
```

Данные запусков сохраняются в Docker volume `loggroup-data`. Исходные загруженные файлы не сохраняются: они удаляются после анализа. Отчёты содержат исходные примеры сообщений, поэтому для демонстрации следует использовать синтетические или обезличенные логи.

## REST API: основные сценарии

1. **Анализ файла:** `POST /api/v1/runs` — multipart-загрузка TEXT/JSONL, параметры периода и уровней. Ответ содержит `run_id`, сводку и ссылки на отчёт.
2. **Сравнение двух анализов:** `POST /api/v1/comparisons` — принимает `baseline_run_id` и `candidate_run_id`; возвращает число новых, исчезнувших, выросших, уменьшившихся и неизменившихся групп. Для CLI используйте `--save-run`, затем `loggroup compare <baseline_id> <candidate_id> --store .data`.

Для каждого запуска доступны `GET /api/v1/runs/{run_id}` и `GET /api/v1/runs/{run_id}/report`. Для сравнения доступны аналогичные endpoints `/api/v1/comparisons/{comparison_id}` и `/report`. Полный контракт и примеры: [`docs/api/README.md`](docs/api/README.md).

Пример анализа через curl:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/runs \
  -F 'file=@examples/demo.log' \
  -F 'format=text' \
  -F 'period=hour'
```

## Структура репозитория

```text
src/loggroup/       прикладная логика, парсеры, API, CLI, отчётность
 tests/             unit-, integration- и API-тесты
 examples/          обезличенные демонстрационные журналы
 docs/product/      паспорт проекта и границы MVP
 docs/requirements/ USM, User Stories, НФТ и трассируемость
 docs/architecture/ архитектурные схемы и последовательности
 docs/adr/          архитектурные решения
 docs/api/          контракт API
 docs/quality/      стратегия и фактические результаты проверок
 docs/acceptance/   программа и методика испытаний
 docs/operations/   инструкция запуска и диагностики
 docs/defense/      сценарий, слайды и вопросы к защите
 docs/team.md       состав команды и вклад
 scripts/           запуск, demo, smoke test и quality gate
 .github/workflows/ CI и проверочный CD
```

## Проверки разработчика

```powershell
ruff check .
ruff format --check src tests scripts/check_business_coverage.py
pytest --cov=loggroup --cov-report=term-missing
```

Runtime dependencies зафиксированы в [`requirements.lock`](requirements.lock); версии прямых зависимостей также указаны в `pyproject.toml`. Dev-инструменты имеют точные версии в optional dependency group.

## Материалы защиты

- [Презентация PowerPoint](docs/defense/LogGroup_защита.pptx)
- [Презентация PDF](docs/defense/LogGroup_защита.pdf)
- [Сценарий выступления и demo](docs/defense/script.md)
- [Вопросы к защите](docs/defense/questions.md)
- [Чек-лист записи видео](docs/defense/recording-checklist.md)

## Архитектурные принципы

- Модульный монолит, а не набор микросервисов.
- CLI и REST API — два адаптера одного application layer; алгоритмы не дублируются.
- Базовый pipeline остаётся детерминированным и объяснимым.
- Сохранение результатов — файловое и атомарное; отдельная СУБД не используется.
- Сервис по умолчанию доступен только на loopback-интерфейсе.
- Генератор и оценщик качества изолированы от рабочего конвейера.

Подробности: [архитектура](docs/architecture/README.md), [ADR](docs/adr/), [изменение объёма](docs/scope-change.md), [результаты benchmark](docs/quality/benchmark-results.md), [сценарий защиты](docs/defense/script.md), [вопросы к защите](docs/defense/questions.md), [чек-лист записи](docs/defense/recording-checklist.md), [команда](docs/team.md).

## CI/CD

На Pull Request выполняются quality gates и сборка контейнера. После push в `main` образ публикуется в GHCR с тегом `sha-<commit>` и digest; отдельный CD workflow после успешного CI скачивает именно этот образ, запускает его в изолированной среде GitHub Actions и выполняет smoke-тест двух бизнес-сценариев. Логи, JSON-ответы, архивы отчётов и image digest сохраняются как workflow artifacts. Это временная проверочная среда, а не постоянно доступный стенд для преподавателя.

## Результаты поставки

Контрольная сборка: `2dff486da489d581060574317f14e2cbc7583752` ([CI](https://github.com/haipman1/loggroup_hse/actions/runs/50685810975), [CD](https://github.com/haipman1/loggroup_hse/actions/runs/50686022043)).

- CI: тесты, покрытие, Ruff, mypy, аудит зависимостей, Bandit, проверка секретов и Trivy — успешно.
- CD: контейнер развёрнут на изолированном GitHub runner, health check и два бизнес-сценария успешно проверены.
- [Протокол и digest контрольного образа](docs/quality/evidence/github-2026-12-21.md).

## Контрольные точки

[Индекс артефактов КТ1–КТ4](docs/checkpoints/README.md). Пакет накопительный. Точные SHA сдаваемых тегов определяются через Git; контрольные точки предъявляются одним комплектом, а не как четыре ранее принятых этапа.

| Тег | Содержание | Статус |
|---|---|---|
| `cp1` | Проблема, ценность, MVP, USM, истории, НФТ | Документы подготовлены; расширение сервисным адаптером предложено |
| `cp2` | Архитектура, контракты, ADR, технический каркас, CI | Архитектура и каркас готовы; CI прошёл |
| `cp3` | MVP, тесты, quality gates, CD в тестовой среде | MVP и CI/CD проверены |
| `cp4` | ПСИ, НФТ, эксплуатация, rollback | ПСИ и доставка проверены частично; итог отката в протоколе поставки |
| `v1.0.0` | Релиз и комплект к защите | Не выпущен |

Ссылки на исходный контрольный CI/CD приведены выше; результаты итогового релиза фиксируются в GitHub Release. См. [матрицу трассируемости](docs/requirements/traceability.md).

## Авторство

Индивидуальный программный проект: Юрьев Егор Юрьевич, группа БКНАД242. Руководитель: Дюкина Элина Маратовна. Название проекта и исходная постановка соответствуют согласованной теме. [Состав команды, вклад и использование AI](docs/team.md).
