# Программа и методика приёмочных испытаний (ПСИ)

**Объект:** LogGroup 0.1.0.  
**Статус:** протокол локальных и контейнерных проверок; отдельные сценарии ещё требуют приёмки.

## Паспорт прогона

- Контрольная версия / commit SHA: 0.1.0 / `2dff486da489d581060574317f14e2cbc7583752`.
- Исполнитель: Юрьев Егор Юрьевич.
- Среда: Python 3.12/3.13; Docker Engine и Docker Compose для контейнерного сценария.
- Внешние зависимости: отсутствуют.
- Тестовые данные: `examples/demo.log`, синтетические наборы с фиксированным seed.

## Подготовка

1. Получить чистый checkout репозитория.
2. Создать виртуальное окружение и установить `.[dev]` либо выполнить `docker compose up --build -d`.
3. Проверить `/health`.
4. Сгенерировать контрольный набор командой `loggroup generate --records 1000 --seed 42 --format both`.
5. После испытаний удалить временные входные файлы и остановить контейнеры; отчёты оставить как доказательства.

## Сценарии

| ID | Требование | Действия | Ожидаемый результат | Текущий статус |
|---|---|---|---|---|
| AT-001 | US-001 / AC-001 | Проанализировать `examples/demo.log` в TEXT | Созданы groups.csv, timeline.csv, diagnostics.csv, report.html; сводка совпадает с контрольным ожиданием | PASS — unit/integration test |
| AT-002 | US-001 / AC-002 | Проанализировать JSONL sample | JSONL приводится к общей Event-модели | PASS — test |
| AT-003 | US-001 / AC-003..004 | Передать варианты user ID и HTTP 404/500 | Динамические ID объединяются, разные HTTP-коды разделяются | PASS — test |
| AT-004 | US-001 / AC-005 | Добавить INFO и повреждённую строку | INFO фильтруется, повреждённая строка учитывается, pipeline завершается | PASS — test |
| AT-005 | US-001 / AC-006 | Перемешать timestamp | first_seen/last_seen вычислены по времени, не по порядку строк | PASS — test |
| AT-006 | US-003 / AC-010..012 | Создать два запуска и сравнить | Статусы NEW/RESOLVED/INCREASED/DECREASED/UNCHANGED корректны | PASS — test |
| AT-007 | US-003 / AC-013 | Передать неизвестный ID | API возвращает 404; отчёт не создаётся | PARTIAL — неизвестный run проверен; отдельный неизвестный comparison ещё не проверен |
| AT-008 | US-004 / AC-014..016 | Сгенерировать набор с seed=42 и оценить | Повторяемые данные, независимые метки, pairwise metrics и учёт повреждённых строк | PASS — контрольный набор 10k, оба формата, seed=20261220 |
| AT-009 | NFR-001 | Benchmark 10k/100k/1M | Сохранены время и peak RSS с описанием стенда | PARTIAL — локальный прогон зафиксирован; повторить на учебном стенде |
| AT-010 | NFR-005 | Upload >25 MiB и попытка path traversal | HTTP 413; ID traversal отклонён; исходный файл удалён | PASS — 413 и очистка upload проверены тестами |
| AT-011 | NFR-008 | Запуск контейнера из CI-образа на runner | Контейнер healthy, API smoke проходит | PASS — [CD](https://github.com/haipman1/loggroup_hse/actions/runs/50686022043); отдельный независимый Compose-запуск не подтверждён |
| AT-012 | CI/CD | Push в main | CI зелёный; тестовый deployment и smoke выполнены на том же SHA | PASS — [CI](https://github.com/haipman1/loggroup_hse/actions/runs/50685810975), [CD](https://github.com/haipman1/loggroup_hse/actions/runs/50686022043) |
| AT-013 | Эксплуатация | Восстановить копию данных и запустить предыдущий проверенный digest | Health OK, отчёты совпадают по содержимому с отчётами до остановки | PASS — [CD](https://github.com/haipman1/loggroup_hse/actions/runs/50687261582); откат и восстановление отчётов |

## Протокол

Для каждого фактического прогона записать дату, commit SHA, ОС, CPU/RAM, версию Python/Docker, команду, ожидаемый результат, фактический результат, PASS/FAIL/BLOCKED и ссылку на CI artifact или лог. Статус PASS нельзя выставлять на основании только планируемого поведения.

## Фактическая локальная проверка 20.12.2026

[pytest / JUnit](https://github.com/haipman1/loggroup_hse/blob/v1.0.0/docs/quality/evidence/pytest.txt), [CLI demo](https://github.com/haipman1/loggroup_hse/blob/v1.0.0/docs/quality/evidence/demo.txt), [HTTP smoke](https://github.com/haipman1/loggroup_hse/blob/v1.0.0/docs/quality/evidence/smoke.txt), [benchmark и holdout](../quality/benchmark-results.md). Рабочая версия 0.1.0 на Python 3.12.16, Linux. Технические проверки локально прошли; первоначальная проверка не включала контейнерную доставку. Последующий результат CI/CD приведён ниже.

## Фактическая контейнерная проверка 21.12.2026

[Протокол CI/CD, SHA и digest](../quality/evidence/github-2026-12-21.md). AT-011 и AT-012: PASS для описанного стенда GitHub Actions. AT-013: PASS, [CD](https://github.com/haipman1/loggroup_hse/actions/runs/50687261582) подтвердил восстановление данных и совпадение отчётов; приёмка преподавателем не подтверждена.
