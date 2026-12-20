# Что делать перед сдачей

1. Распаковать архив, открыть папку loggroup-project в VS Code.
2. Проверить Python: python3 --version (достаточно 3.12 или 3.13).
3. В терминале из этого каталога выполнить python3 scripts/demo.py; затем open demo-output/text/report.html (macOS). На Windows — py -3.12 scripts/demo.py.
4. Открыть docs/defense/LogGroup_защита.pdf или PPTX. Текст для речи и точная последовательность демонстрации — docs/defense/script.md.
5. Опубликовать содержимое каталога в отдельный private GitHub-репозиторий loggroup_hse. Из терминала сначала перейти в каталог `loggroup-project`, убедиться, что есть `pyproject.toml`, `src/loggroup/analysis.py` и `docs/checkpoints/README.md`. Только из этой папки выполнять `git init -b main`, `git add .`, `git status --short`. После проверки списка: `git commit -m "init"`, `git remote add origin https://github.com/haipman1/loggroup_hse.git`, `git push -u origin main`. Не запускать `git init` и `git add .` в домашнем каталоге. Добавить руководителя в Settings → Collaborators. Не загружать реальные логи или папки .venv, .data, demo-output.
6. В GitHub Actions проверить CI и CD. На 21.12.2026 локально прошли 42 теста (91.10%), CLI и HTTP smoke. До зелёного прогона и подтверждения отката КТ3/КТ4 по общему регламенту считаются не полностью закрытыми. Не ставить теги или статусы приёмки задним числом.
7. Индекс всех КТ: docs/checkpoints/README.md. Руководителю передать ссылку на GitHub, PDF и свой видеоролик. Исходный файл КТ1 находится в docs/checkpoints.
8. Для записи на Mac: Cmd+Shift+5 → Записать весь экран или область → Параметры → нужный микрофон. Записать слайды, затем терминал и отчёт. Проверить звук и читаемость; сохранить видео.

Предлагаемый текст руководителю: «Элина Маратовна, добрый день! Подготовил реализацию LogGroup и материалы контрольных точек, результаты тестов и презентацию. Репозиторий: [ссылка]. Документы КТ — в docs/checkpoints/README.md. Видео защиты: [ссылка]. Подскажите, пожалуйста, достаточно ли такого формата сдачи?»
