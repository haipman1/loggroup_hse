# Архитектура LogGroup

Архитектура построена как модульный монолит. REST API и CLI являются адаптерами; оба вызывают одну и ту же прикладную логику. Схемы исходно хранятся в Mermaid, экспорт SVG лежит рядом.

| ID | Схема | Назначение |
|---|---|---|
| D-01 | [Контекст](context.mmd) / [SVG](context.svg) | Пользователь, локальные файлы и граница системы |
| D-02 | [Компоненты](containers.mmd) / [SVG](containers.svg) | API/CLI, application services, парсеры, core и file store |
| D-03 | [Развёртывание](deployment.mmd) / [SVG](deployment.svg) | Docker Compose, loopback binding и data volume |
| D-04 | [Модель данных](data-model.mmd) / [SVG](data-model.svg) | Event, GroupSummary, RunManifest, ComparisonManifest |
| S-01 | [Анализ файла](sequence-analysis.mmd) / [SVG](sequence-analysis.svg) | Основной сквозной сценарий |
| S-02 | [Сравнение анализов](sequence-compare.mmd) / [SVG](sequence-compare.svg) | Сценарий изменения профиля ошибок |
| S-03 | [Отказ/ошибка входа](sequence-failure.mmd) / [SVG](sequence-failure.svg) | Обработка некорректного файла и cleanup |

## Поток обработки

`TEXT/JSONL -> Event adapter -> level filter -> normalization -> fingerprint grouping -> aggregation -> CSV/HTML`.

`Event` содержит `timestamp`, `level`, `message`, `source_file`, `line_number`. Timestamp приводится к UTC. Группа определяется парой `(level, normalized_message)`; fingerprint — SHA-256 от этой пары. Временная агрегация использует UTC.

## Важные границы

- Генератор, sidecar-разметка, оценщик и benchmark не входят в runtime pipeline.
- API не дублирует парсинг/нормализацию/группировку.
- File repository хранит manifest и выходные артефакты; исходный загруженный лог не сохраняется.
- Нет внешних сервисов, брокера, СУБД или распределённых компонентов.
- API публикуется только на loopback в Docker Compose; удалённый доступ и multi-user режим вне scope.
