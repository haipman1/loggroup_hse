# Материалы контрольных точек и защита

Проект: инструмент группировки повторяющихся ошибок в журналах приложений (LogGroup).
Автор: Юрьев Егор Юрьевич, БКНАД242. Руководитель: Дюкина Элина Маратовна.
Версия: 0.1.0, локально проверенный комплект, повторная проверка 21.12.2026. Статус: подготовлен для представления, не принят преподавателем.

## КТ1 — проблема, ценность и требования

- [Исходный отчёт КТ1](KT1_исходный_отчёт.docx) (без изменений); [согласованная редакция PDF](KT1_согласованная_редакция.pdf).
- [Паспорт](../product/brief.md); [USM](../requirements/usm.svg), [исходник](../requirements/usm.mmd); [истории](../requirements/stories.md); [НФТ](../requirements/nfr.md); [план](../backlog.md); [команда](../team.md).
- Исходная CLI-постановка сохранена. [Локальный API и сравнение](../scope-change.md) — дополнительный интерфейс по общему сервисному регламенту, подтверждение руководителя не получено.
- Тег cp1 — после фиксации сдаваемого пакета.

## КТ2 — архитектура, каркас, контракт

- [Архитектура](../architecture/README.md), [контекст](../architecture/context.svg), [контейнеры](../architecture/containers.svg), [модель данных](../architecture/data-model.svg), [развёртывание](../architecture/deployment.svg).
- [Успешный анализ](../architecture/sequence-analysis.svg), [сравнение](../architecture/sequence-compare.svg), [ошибочный сценарий](../architecture/sequence-failure.svg); рядом исходники mmd.
- [ADR](../adr/), [OpenAPI JSON](../api/openapi.json), [документация API](../api/README.md).
- [Код](../../src/loggroup/), [Dockerfile](../../Dockerfile), [CI](../../.github/workflows/ci.yml), [фактический CLI demo](../quality/evidence/demo.txt), [HTTP smoke](../quality/evidence/smoke.txt).
- Тег cp2 после фиксации пакета. Локальный каркас работает, факт CI/сборки контейнера отсутствует.

## КТ3 — MVP и качество

- [Тесты](../../tests/), [стратегия](../quality/test-strategy.md), [отчёт качества](../quality/report.md), [JUnit](../quality/evidence/recheck-2026-12-21/junit.xml), [pytest](../quality/evidence/recheck-2026-12-21/pytest.txt).
- [Измерения 10k/100k/1M](../quality/benchmark-results.md), [данные](../quality/evidence/benchmark.json); [контрольный набор](../quality/evidence/holdout.json).
- [CD workflow](../../.github/workflows/cd.yml) — проверочная доставка в GitHub runner, без выделенной инфраструктуры.
- Тег cp3 после подтверждения CI/CD.

## КТ4 — релиз-кандидат

- [ПСИ](../acceptance/psi.md), [трассируемость](../requirements/traceability.md), [runbook](../operations/runbook.md).
- [Аудит runtime](../quality/evidence/pip-audit.txt), [Bandit](../quality/evidence/bandit.txt).
- [Локальный smoke](../quality/evidence/smoke.txt), [ответ сравнения](../quality/evidence/comparison.json).
- Блокеры: зелёный GitHub pipeline, digest, container scan, доставка и доказательство отката. Тег cp4 после устранения блокеров.

## Защита

- [PDF](../defense/LogGroup_защита.pdf), [PPTX](../defense/LogGroup_защита.pptx), [текст и сценарий](../defense/script.md), [ответы](../defense/questions.md), [чек-лист](../defense/recording-checklist.md).
- Демонстрация: python3 scripts/demo.py в корне репозитория. Docker не требуется.
- v1.0.0 — после готовности релиза; запись и приёмка пока отсутствуют.

## Фиксация сдачи

Пакет накопительный; README — индекс. При публикации проверить Actions, сохранить ссылку на run и digest, зафиксировать SHA (git rev-parse HEAD). Теги cp1/cp2/cp3/cp4 ставить только на предъявляемый снимок. Не подделывать даты, историю или факт принятия.
