# REST API

Машиночитаемый контракт: [`openapi.json`](openapi.json). Swagger UI доступен по `/docs`.

## 1. Создать анализ

```bash
curl -X POST http://127.0.0.1:8000/api/v1/runs \
  -F 'file=@examples/demo.log' \
  -F 'format=text' \
  -F 'period=hour' \
  -F 'levels=ERROR,CRITICAL,FATAL'
```

Ответ содержит `run_id`, `summary`, `details_url`, `report_url`. Допустимые `format`: `auto`, `text`, `jsonl`; `period`: `hour`, `day`. Upload ограничен 25 MiB по умолчанию.

## 2. Получить сводку и архив отчёта

```bash
curl http://127.0.0.1:8000/api/v1/runs/<run_id>
curl -L http://127.0.0.1:8000/api/v1/runs/<run_id>/report -o report.zip
```

## 3. Сравнить два анализа

```bash
curl -X POST http://127.0.0.1:8000/api/v1/comparisons \
  -H 'Content-Type: application/json' \
  -d '{"baseline_run_id":"<baseline_uuid>","candidate_run_id":"<candidate_uuid>"}'
```

Статусы сравнения: `NEW`, `RESOLVED`, `INCREASED`, `DECREASED`, `UNCHANGED`.

## Ошибки

- `400` — входной файл не удалось прочитать/обработать как выбранный формат.
- `413` — upload превышает настроенный лимит.
- `404` — неизвестный run/comparison ID.
- `422` — неверный формат параметров, период или тело запроса.

API не имеет аутентификации и предназначен только для локального использования. Docker Compose публикует его на `127.0.0.1:8000`.
