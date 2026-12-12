# Протокол и программа испытаний
Редакция документации 0.7, 12.12.2026. Статус: проект на согласование. При конфликте с предыдущими разделами действует настоящее дополнение; исторические утверждения не являются текущей спецификацией. Код кандидата исследован статически; Windows-журнал относится к предыдущей редакции. Внешний диалог недоступен.

Предыдущая редакция: журнал 12.12.2026. Кандидат: все Windows-тесты NOT RUN.

| ID | Команда | Предыдущая редакция | Кандидат |
|---|---|---|---|
| P01 | `main.bat help` | PASS | NOT RUN |
| P02 | `main.bat doctor all` | PASS | NOT RUN |
| P03 | `main.bat test` | PASS | NOT RUN |
| P04 | `main.bat build winapi` | PASS | NOT RUN |
| P05 | `main.bat run winapi` | PASS | NOT RUN |
| P06 | `main.bat build gtk` | PASS | NOT RUN |
| P07 | `main.bat run gtk` | PASS | NOT RUN |
| P08 | `main.bat build all` | PASS | NOT RUN |
| P09 | `main.bat status all` | PASS | NOT RUN |
| P10 | `main.bat baseline` | PASS | NOT RUN |
| P11 | `check.bat all` | PASS | NOT RUN |
| P12 | `repo.bat` | PASS | NOT RUN |
| P13 | `main.bat report` | FAIL PGR-11 | NOT RUN |
| P14 | `main.bat verify all` | NOT RUN | NOT RUN |

После P08 и P14 повторить run all. P10 только после проверки diff. P14 требует существующих артефактов. Проверять ERRORLEVEL сразу после команды.

| ID | Инъекция в отдельной копии | Ожидается |
|---|---|---|
| N01 | invalid | 1 |
| N02 | RC не число | 2 при build |
| N03 | GCC недоступен | 3 |
| N04 | #error в main.cpp | 4, старый EXE неизменен |
| N05 | вызов неопределённой функции | 5, старый EXE неизменен |
| N06 | провал assertion | 7 |
| N07 | изменить исходник после baseline | 10 при check |
| N08 | изменить EXE | 10 при run, не запускать |
| N09 | отключить сеть | build/test/report без скачивания |
| N10 | сравнить PATH и Git до/после | без изменений |
| N11 | изменить эталон GCC | advisory FAIL, сборка не блокируется |
| N12 | пересобрать после запуска | run NOT_RUN, история прежнего хеша сохранена |
| N13 | кириллица в PDF | текущий escape; нативные глифы отложены |

Все N-тесты NOT RUN на Windows. Для каждого сохранить команду, код, ожидаемое/фактическое, session path и SHA-256 до/после. Не обновлять baseline во время инъекции.
