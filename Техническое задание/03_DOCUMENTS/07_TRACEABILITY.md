# Матрица трассируемости

> 0.4. Связи с требованиями 0.3, без заявления о реализации.

| Источник | Требование | Модуль (проект) | Тест | Этап | Статус |
|---|---|---|---|---|---|
| P01 | R01.01 | platform_win | T01.01 | 1 | NOT RUN |
| P01 | R01.02 | platform_win | T01.02 | 1 | NOT RUN |
| P01 | R01.03 | platform_win | T01.03 | 1 | NOT RUN |
| P01 | R01.04 | platform_win | T01.04 | 1 | NOT RUN |
| P02 | R02.01 | git_adapter | T02.01 | 1 | NOT RUN |
| P02 | R02.02 | git_adapter | T02.02 | 1 | NOT RUN |
| P02 | R02.03 | git_adapter | T02.03 | 1 | NOT RUN |
| P02 | R02.04 | git_adapter | T02.04 | 1 | NOT RUN |
| P02 | R02.05 | git_adapter | T02.05 | 1 | NOT RUN |
| P01,P02 | R03.01 | compare | T03.01 | 1 | NOT RUN |
| P01,P02 | R03.02 | compare | T03.02 | 1 | NOT RUN |
| P01,P02 | R03.03 | compare | T03.03 | 1 | NOT RUN |
| P01,P02 | R03.04 | compare | T03.04 | 1 | NOT RUN |
| P06 | R04.01 | write_policy | T04.01 | 1–5 | NOT RUN |
| P06 | R04.02 | write_policy | T04.02 | 1–5 | NOT RUN |
| P05,P06 | R05.01 | export | T05.01 | 1 | NOT RUN |
| P05,P06 | R05.02 | export | T05.02 | 1 | NOT RUN |
| P03 | R06.01 | ioc_reader | T06.01 | 2 | NOT RUN |
| P03 | R06.02 | ioc_reader | T06.02 | 2 | NOT RUN |
| P03 | R06.03 | ioc_reader | T06.03 | 2 | NOT RUN |
| P03 | R07.01 | clock_model | T07.01 | 2 | NOT RUN |
| P03 | R07.02 | clock_model | T07.02 | 2 | NOT RUN |
| P03 | R07.03 | clock_model | T07.03 | 2 | NOT RUN |
| P03 | R07.04 | clock_model | T07.04 | 2 | NOT RUN |
| P03 | R08.01 | constraints | T08.01 | 2 | NOT RUN |
| P03 | R08.02 | constraints | T08.02 | 2 | NOT RUN |
| P03 | R08.03 | constraints | T08.03 | 2 | NOT RUN |
| P04 | R09.01 | c_adapter | T09.01 | 3 | NOT RUN |
| P04 | R09.02 | c_adapter | T09.02 | 3 | NOT RUN |
| P04 | R09.03 | c_adapter | T09.03 | 3 | NOT RUN |
| P05 | R10.01 | diagnosis | T10.01 | 4 | NOT RUN |
| P05 | R10.02 | diagnosis | T10.02 | 4 | NOT RUN |
| P05 | R10.03 | diagnosis | T10.03 | 4 | NOT RUN |
| P05,P06 | R11.01 | probe | T11.01 | 4 | NOT RUN |
| P05,P06 | R11.02 | probe | T11.02 | 4 | NOT RUN |
| P05,P06 | R11.03 | probe | T11.03 | 4 | NOT RUN |
| P06 | R12.01 | status | T12.01 | 1–5 | NOT RUN |
| P06 | R12.02 | status | T12.02 | 1–5 | NOT RUN |
| P06 | R12.03 | status | T12.03 | 1–5 | NOT RUN |
| P01 | R13.01 | build_adapter | T13.01 | 5 | NOT RUN |
| P01 | R13.02 | build_adapter | T13.02 | 5 | NOT RUN |
| P05,P06 | R14.01 | import | T14.01 | 5 | NOT RUN |
| P05,P06 | R14.02 | import | T14.02 | 5 | NOT RUN |
| P06 | N01 | Сквозное ограничение | TN01 | 1 | NOT RUN |
| P06 | N02 | Сквозное ограничение | TN02 | 1 | NOT RUN |
| P06 | N03 | Сквозное ограничение | TN03 | 1 | NOT RUN |
| P06 | N04 | Сквозное ограничение | TN04 | 1 | NOT RUN |
| P06 | N05 | Сквозное ограничение | TN05 | 1 | NOT RUN |
| P06 | N06 | Сквозное ограничение | TN06 | 1 | NOT RUN |
| P06 | N07 | Сквозное ограничение | TN07 | 1–5 | NOT RUN |
| P06 | N08 | Сквозное ограничение | TN08 | 2 | NOT RUN |
| P06 | N09 | Сквозное ограничение | TN09 | 1 | NOT RUN |

Покрытие планом: 52/52 ID. Покрытие выполненными тестами: 0. Родительские R01–R14 не считаются дополнительными атомарными требованиями. При изменении ID обновить ТЗ, тест, модуль, риск и журнал. Источник P06 для N — предварительная группировка, не замена исходным требованиям.


## Уточнение редакции 0.6 (приоритет над противоречащими предложениями выше)

Связи каркаса: main.bat → KD-01–05,08–12; repo.bat → KD-06–07; core/ → будущие R01–R14. Фактическое покрытие диагностических требований не подтверждено.
