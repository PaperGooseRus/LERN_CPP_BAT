# Физическая структура
## AS-IS
```text
main.cpp
main.bat
repo.bat
TODO.md
.gitignore
core/ (пусто)
gui/qt/app.cpp, app.hpp
gui/gtk/app.cpp, app.hpp
build/compiler/FLAG_*.txt
build/version/{MAJOR,MINOR,PATCH,RC}.txt
build/script/{pre_build,post_build}.bat
build/{TOOLS,STATE,BUILD_STATUS}.txt
bin/main.exe
Техническое задание/ (методология и формы)
```
## TO-BE (предложение)
Сохранить корневые main.cpp, main.bat, repo.bat и существующие GUI. Размещать диагностические модули в core/; добавлять только по мере реализации. Документацию разместить в docs/ с четырьмя каталогами текущего комплекта. Не переносить конфигурацию build/ в bin/.
```mermaid
flowchart TD
 main --> Qt[gui/qt]
 main --> GTK[gui/gtk]
 Qt --> App[core/application]
 GTK --> App
 App --> QA[core/qt]
 App --> SA[core/stm32]
 App --> Model[core/model]
 QA --> Platform[core/platform/windows]
 SA --> Model
```
GUI выбирается при компиляции, не во время исполнения. Qt как объект диагностики не равен Qt как GUI. GTK — дополнительный интерфейс, не новая предметная область. Предлагаемые core/application, core/model, core/qt, core/stm32, core/platform/windows и tests/ пока отсутствуют. Первый срез: получение PATH → наблюдения → вывод в выбранном GUI. CLI оставить открытым решением, не считать реализованным.


## Актуализация 0.7
Редакция документации 0.7, 12.12.2026. Статус: проект на согласование. При конфликте с предыдущими разделами действует настоящее дополнение; исторические утверждения не являются текущей спецификацией. Код кандидата исследован статически; Windows-журнал относится к предыдущей редакции. Внешний диалог недоступен.

Текущая архитектура и контракты: [INFRASTRUCTURE/01_DESIGN](../INFRASTRUCTURE/01_DESIGN.md). Протокол: [03_TEST_PROTOCOL](../INFRASTRUCTURE/03_TEST_PROTOCOL.md). Исторические сведения о Qt GUI, автоматическом RC и Git относятся к исходному каркасу. Текущий кандидат WinAPI/GTK4, Python stdlib, раздельные артефакты. Состав и SHA-256 архивов приведены в 06_SOURCE_REGISTER.md.
