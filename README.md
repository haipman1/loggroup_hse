# LogGroup

Инструмент группировки повторяющихся ошибок в журналах приложений.

Читает TEXT и JSONL, отбирает ошибки, нормализует динамические идентификаторы, объединяет повторяющиеся сообщения по уровню и шаблону. Формирует CSV/HTML-отчёты с частотами, временем возникновения и диагностикой. Позволяет сравнить два анализа. CLI и локальный REST API используют общую Python-логику.

Проект индивидуальный: Юрьев Егор Юрьевич, БКНАД242. Руководитель — Дюкина Элина Маратовна.

## Запуск

Python 3.12 или 3.13. Демонстрация не требует установки зависимостей:

```bash
python3.12 scripts/demo.py
open demo-output/text/report.html
```

На Windows: `py -3.12 scripts/demo.py`. Отчёт откройте в браузере.

Произвольный локальный файл (macOS/Linux):

```bash
PYTHONPATH=src python3.12 -m loggroup analyze examples/demo.log --format text --period hour --output report
```

Контейнерный API (Docker Engine и Compose):

```bash
docker compose up --build -d
curl --fail http://127.0.0.1:8000/health
docker compose down
```

API: http://127.0.0.1:8000/docs. [Контракт и примеры запросов](docs/api/README.md). Сервис доступен локально; данные отчётов сохраняются в Docker volume.

## Тесты и эксперимент

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock -r requirements-dev.lock
python -m pip install -e ".[dev]"
pytest --cov=loggroup --cov-report=term-missing
loggroup benchmark --output data/benchmarks --sizes 10000 100000 1000000 --seed 42
```

Windows: создать venv через `py -3.12 -m venv .venv`, активировать `.venv/Scripts/Activate.ps1` и выполнить остальные команды.

[Методика, результаты и контрольный набор](docs/quality/benchmark-results.md).

## Контрольные точки

Изначальный накопительный комплект: `cp1`, `cp2`, `cp3`, `cp4` и `v1.0.0` — подтверждённый SHA `3aed5ebefcbd90c3bac0b95af89a5ad628a8326f`. Теги оригинального комплекта не перемещаются. Упрощение документации не меняет код приложения и результаты испытаний.

| КТ | Артефакты |
|---|---|
| КТ1 | [Согласованная постановка](docs/checkpoints/KT1_согласованная_редакция.pdf), [паспорт](docs/product/brief.md), [USM](docs/requirements/usm.svg) ([исходник](docs/requirements/usm.mmd)), [истории](docs/requirements/stories.md), [НФТ](docs/requirements/nfr.md), [backlog](docs/backlog.md) |
| КТ2 | [Архитектура и схемы](docs/architecture/README.md), [ADR](docs/adr/), [API](docs/api/README.md), [OpenAPI](docs/api/openapi.json), [трассируемость](docs/requirements/traceability.md), [CI](.github/workflows/ci.yml) |
| КТ3 | [Код](src/loggroup/), [тесты](tests/), [стратегия](docs/quality/test-strategy.md), [отчёт качества](docs/quality/report.md), [эксперимент](docs/quality/benchmark-results.md), [CD](.github/workflows/cd.yml) |
| КТ4 | [ПСИ](docs/acceptance/psi.md), [runbook](docs/operations/runbook.md), [CHANGELOG](CHANGELOG.md), [протокол поставки и отката](docs/quality/evidence/github-2026-12-21.md) |
| Защита | [Презентация PDF](docs/defense/LogGroup_защита.pdf), [сценарий демо](docs/defense/script.md) |

## Результаты поставки

Подтверждённая сборка: [v1.0.0](https://github.com/haipman1/loggroup_hse/releases/tag/v1.0.0).
- Commit: `3aed5ebefcbd90c3bac0b95af89a5ad628a8326f`.
- Образ: `ghcr.io/haipman1/loggroup_hse@sha256:1c913b1eb7b2c9b292ae616402d9ef338d76ab4fe117907aa6da680c25180f41`.
- [CI](https://github.com/haipman1/loggroup_hse/actions/runs/50687033574): success — тесты, покрытие, статические проверки, аудит и сборка.
- [CD](https://github.com/haipman1/loggroup_hse/actions/runs/50687261582): success — запуск API, smoke двух бизнес-сценариев, откат и восстановление тестовых данных.
- [Протокол](docs/quality/evidence/github-2026-12-21.md).

CI/CD выполняются во временном окружении GitHub Actions. Независимый запуск преподавателем и принятие КТ не подтверждены.

## Границы и вклад

Исходная согласованная постановка — локальная CLI-утилита. API и сравнение анализов реализованы как минимальное [предложенное расширение](docs/scope-change.md); отдельного подтверждения руководителя пока нет. Не предусмотрены распределённый сбор, пользовательские аккаунты, многострочные stack trace и ML-кластеризация.

Юрьев Егор Юрьевич: требования, реализация, проверка и демонстрация проекта. При подготовке и корректировке кода, тестов, документации и презентации использовался ИИ-ассистент. Автор отвечает за корректность, изучение и объяснение решения на защите.
