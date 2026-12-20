# Отчёт качества

## Повторная проверка 21.12.2026

После упрощения нормализации и устранения дублирования диагностики, без изменения основной архитектуры. Python 3.12.16, Linux.

- [pytest](evidence/pytest.txt): 42 теста прошли; покрытие строк и ветвей 91.10%, ключевые модули не ниже 92.13%. Добавлен тест на Unicode и проверена обработка имени загруженного файла.
- [Повторный pip-audit](evidence/pip-audit.txt): известных уязвимостей в зафиксированных зависимостях не найдено.
- [Ruff, mypy и pip check](evidence/static.txt): успешно. [Bandit](evidence/bandit.txt): 4 Low, нет Medium/High.
- [Локальный HTTP](evidence/smoke.txt) и [CLI](evidence/demo.txt): успешно.
- [Повторный benchmark](evidence/benchmark.json): 100k за 1.3871 с, 1M за 14.1211 с; пиковый RSS до 14.63 MiB. F1 и численность контрольной выборки идентичны первому прогону ([метрики](evidence/holdout.json)).

## Первоначальная проверка 20.12.2026

20.12.2026. Рабочая версия 0.1.0, Python 3.12.16 Linux x86_64; отдельное виртуальное окружение с фиксированными зависимостями. Первоначальный локальный эксперимент предшествовал публикации.

- [pytest](https://github.com/haipman1/loggroup_hse/blob/v1.0.0/docs/quality/evidence/pytest.txt): 41 тест прошёл, совокупное покрытие строк и ветвей 90.84%; минимальное покрытие бизнес-модуля 90.10%. [JUnit](https://github.com/haipman1/loggroup_hse/blob/v1.0.0/docs/quality/evidence/junit.xml).
- Ruff check/format и mypy: локальный прогон прошёл. [Протокол](https://github.com/haipman1/loggroup_hse/blob/v1.0.0/docs/quality/evidence/static.txt).
- Bandit: нет Medium/High; четыре Low относятся к генератору и запуску собственного процесса benchmark. [Отчёт](https://github.com/haipman1/loggroup_hse/blob/v1.0.0/docs/quality/evidence/bandit.txt).
- Обновлены первоначально уязвимые версии anyio, starlette, python-multipart и pytest. [Аудит runtime](https://github.com/haipman1/loggroup_hse/blob/v1.0.0/docs/quality/evidence/pip-audit.txt), [runtime/dev](https://github.com/haipman1/loggroup_hse/blob/v1.0.0/docs/quality/evidence/pip-audit-full.txt).
- CLI и локальный HTTP [smoke](https://github.com/haipman1/loggroup_hse/blob/v1.0.0/docs/quality/evidence/smoke.txt) прошли. [Результат сравнения](https://github.com/haipman1/loggroup_hse/blob/v1.0.0/docs/quality/evidence/comparison.json).
- [Benchmark и эксперимент](benchmark-results.md): 100k за 1.53 с, 1M за 14.75 с, RSS 21.44 MiB. Синтетический F1=1.0.
- Предупреждение Starlette: TestClient через httpx устаревает; тесты проходят.

## Проверки GitHub Actions 21.12.2026

Commit `2dff486da489d581060574317f14e2cbc7583752`: [CI](https://github.com/haipman1/loggroup_hse/actions/runs/50685810975) и [CD](https://github.com/haipman1/loggroup_hse/actions/runs/50686022043) завершились успешно. [Протокол, покрытие из CI и идентификатор образа](evidence/github-2026-12-21.md).

Откат и восстановление данных успешно проверены в [CD](https://github.com/haipman1/loggroup_hse/actions/runs/50687261582). Запуск независимым участником и принятие преподавателем не подтверждены.
