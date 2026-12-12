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
