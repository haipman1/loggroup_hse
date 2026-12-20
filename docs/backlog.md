# Backlog MVP

| ID | Задача | Приоритет | Оценка | Зависимость / доказательство | Статус |
|---|---|---|---|---|---|
| T-001 | Уточнить согласование REST API и сравнения двух запусков | Must | 1 | Ответ руководителя; `scope-change.md` | BLOCKED — запрос не отправлен |
| T-002 | Завершить парсеры TEXT/JSONL и диагностику | Must | 2 | AC-001..006; parser tests | PARTIAL |
| T-003 | Завершить правила нормализации и контрпримеры | Must | 3 | normalizer tests, spec | PARTIAL |
| T-004 | Завершить группировку, статистику и timeline | Must | 3 | analysis tests | PARTIAL |
| T-005 | Завершить CSV/HTML и безопасное экранирование | Must | 2 | report tests | PARTIAL |
| T-006 | Завершить REST API и file repository | Must* | 3 | API contract and E2E tests | PARTIAL |
| T-007 | Завершить сравнение запусков | Must* | 2 | AC-010..013 | PARTIAL |
| T-008 | Расширить генератор, holdout и pairwise evaluator | Must | 3 | AC-014..016 | PARTIAL |
| T-009 | Добавить benchmark 10k/100k/1M и записать результаты | Must | 3 | NFR-001 | TODO |
| T-010 | Поднять CI, lint, coverage, security checks | Must | 2 | CI green on commit SHA | TODO |
| T-011 | Проверить Docker Compose и CD smoke deployment | Must | 2 | CD run artifact | TODO |
| T-012 | Завершить архитектурные схемы, ADR, OpenAPI и ПСИ | Must | 3 | docs/ | PARTIAL |
| T-013 | Подготовить презентацию и запись защиты | Must | 3 | defense script + final build | TODO |

`*` Для сервисного регламента; до подтверждения руководителя эти задачи остаются предлагаемым изменением исходного CLI scope.
