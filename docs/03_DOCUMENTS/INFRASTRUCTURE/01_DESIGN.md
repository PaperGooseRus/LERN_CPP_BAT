# Инфраструктура: фактическая архитектура кандидата
Редакция документации 0.7, 12.12.2026. Статус: проект на согласование. При конфликте с предыдущими разделами действует настоящее дополнение; исторические утверждения не являются текущей спецификацией. Код кандидата исследован статически; Windows-журнал относится к предыдущей редакции. Внешний диалог недоступен.

main.bat запускает bootstrap; bootstrap ищет интерпретатор venv, проверяет sys.prefix, создаёт venv --without-pip при отсутствии. driver использует subprocess без shell, рабочий каталог корень. GCC получает относительные пути. Компиляция и линковка в build/obj/<target>/attempt-*, затем os.replace EXE и state отдельно. Это не единая атомарная транзакция.

| Файл | Контракт |
|---|---|
| session.json | code, message, events, report; при ошибке отчёта report_error |
| inventory.json | относительные пути → SHA-256 |
| tools-<target>.json | compiler, version, machine, gtk, includes, libraries |
| test-result.json | status, source_sha256, artifact_tested=false; только успешные тесты |
| checksums.json | schema=1, sha256 map; обновление явно baseline |
| state/<target>.json | version, artifact, sha256, source_sha256, build, run, test, last_successful_run, session |
| report.pdf | PDF 1.4, Courier, A4, страницы, эвристическое выделение, JSON и журналы |

source_sha256 — хеш сериализованного inventory, включает документы и конфигурацию, не гарантирует неизменность файлов во время сборки. check проверяет хеш EXE, но не сопоставляет source_sha256 с текущим inventory. status читает JSON, не проверяет целостность. verify требует baseline и существующие EXE, проверяет, пересобирает и проверяет снова; GUI вручную. PDF не содержит нативных кириллических глифов.

Коды: 0 OK, 1 ARGUMENTS, 2 CONFIG, 3 DEPENDENCY, 4 BUILD, 5 LINK, 6 RUN, 7 TEST, 8 GIT, 9 IO, 10 STATE, 11 REPORT, 12 INTERNAL. C++ Error/Result дополнительно содержит native и GUI 20–22. Диагностический PASS/FAIL/UNKNOWN не равен коду процесса.
