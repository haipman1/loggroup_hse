# Runbook

## Локальный запуск без Docker

```bash
python -m venv .venv
# Linux/macOS
. .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
python -m pip install -e ".[dev]"
loggroup analyze examples/demo.log --format text --period hour --output report
```

## Запуск API через Docker Compose

```bash
docker compose up --build -d
docker compose ps
curl --fail http://127.0.0.1:8000/health
docker compose logs --tail=100 loggroup
```

API слушает порт 8000 внутри контейнера, host port опубликован только на 127.0.0.1. Данные результатов хранятся в volume `loggroup-data`.

## Остановка и удаление данных

```bash
docker compose down
# Удалять persistent results только при явном согласии:
docker compose down -v
```

## Диагностика

### API не отвечает

1. `docker compose ps` — проверить состояние контейнера.
2. `docker compose logs --tail=100 loggroup` — проверить traceback/ошибки запуска.
3. `docker inspect loggroup` — проверить health status.
4. Проверить, что порт 8000 не занят другим процессом.

### Анализ возвращает 400/422

1. Проверить формат: TEXT — `timestamp LEVEL message`; JSONL — объект с `timestamp`, `level`, `message` на каждой строке.
2. Проверить ISO-8601 timestamp и непустые level/message.
3. Проверить `period` (`hour` или `day`) и список уровней.
4. Повреждённые отдельные строки не должны прерывать анализ; они отражаются в `malformed_records` и `diagnostics.csv` (номер строки и причина, первые 1000 диагностик).

### Upload возвращает 413

Максимальный размер API-upload по умолчанию 25 MiB. Для больших файлов использовать CLI; изменение API-лимита требует пересмотра NFR и риска по ресурсам.

## Безопасность и данные

- Не публиковать API в общедоступную сеть.
- Не загружать production-логи с персональными данными без обезличивания.
- Исходный upload удаляется после анализа; отчёт хранит до трёх исходных примеров на группу.
- Для удаления результатов выполнить `docker compose down -v`; команда удаляет volume целиком.

## Rollback

Для локального Docker-стенда сохранить предыдущий image tag. При неудачном обновлении остановить текущий контейнер и запустить предыдущий image tag с тем же volume. Схема данных — файловые manifest/CSV; миграции не требуются. Проверить `/health` и повторно скачать ранее созданный отчёт.


## CI/CD и immutable image

- Pull Request: quality gates, тесты, coverage, dependency audit, secret scan и container build.
- Push в `main`: сборка и публикация `ghcr.io/<owner>/<repo>:sha-<commit>` в GHCR; фиксируются OCI digest и SBOM/provenance.
- CD запускается после успешного CI, скачивает image с тем же SHA-тегом и выполняет smoke для анализа и сравнения.
- Проверочные логи, JSON-ответы, ZIP-отчёты, image ID и registry digest доступны в GitHub Actions artifacts.
- GitHub Actions runner временный. Для независимой приёмки преподавателем нужен отдельный постоянный учебный VM/host; его адрес, доступы и deployment secrets пока не настроены.

Для rollback в постоянной среде использовать предыдущий проверенный image digest, а не `latest`. Запускать предыдущий digest с тем же data volume и проверить `/health` и скачивание старого отчёта.

### Проверка отката и восстановления

Предыдущий подтверждённый образ: `ghcr.io/haipman1/loggroup_hse@sha256:6119d7fe263d7288096cee1b31dc756e41193ed1a082d2af2050e7ac29434015` (commit `2dff486da489d581060574317f14e2cbc7583752`, [CI](https://github.com/haipman1/loggroup_hse/actions/runs/50685810975), [CD](https://github.com/haipman1/loggroup_hse/actions/runs/50686022043)). Итоговый CD после обычного smoke останавливает текущий контейнер, архивирует тестовые данные, восстанавливает их в отдельный volume и запускает предыдущий образ по digest. Проверяет /health и содержимое ранее сформированных архивов анализа и сравнения. Логи и отчёт проверки сохраняются в артефакте CD. Проверка затрагивает только синтетические данные во временной среде; возврат к старой сборке проверяется без изменения схемы данных. Фактический результат фиксируется по запуску, а не по наличию workflow.

Фактический результат для `3aed5ebefcbd90c3bac0b95af89a5ad628a8326f`: [CD](https://github.com/haipman1/loggroup_hse/actions/runs/50687261582) прошёл; [протокол](../quality/evidence/github-2026-12-21.md).
