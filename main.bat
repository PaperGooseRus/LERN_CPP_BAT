@echo off
setlocal enabledelayedexpansion

chcp 65001 >nul
cls

echo СБОРКА...
echo.

REM --- выбор GUI ---
set "GUI=QT"
if /i "%~1"=="gtk" set "GUI=GTK"

REM --- проверка зависимостей ---
where g++ >nul 2>&1 || (echo ОШИБКА: G++ НЕ НАЙДЕН В PATH.& exit /b 1)
where git >nul 2>&1 || (echo ОШИБКА: GIT НЕ НАЙДЕН В PATH.& exit /b 1)

if not exist main.cpp (
    echo ОШИБКА: ФАЙЛ MAIN.CPP НЕ НАЙДЕН.
    exit /b 1
)

REM --- первая философия: build\ обязательна ---
if not exist build (
    echo ОШИБКА: ПАПКА BUILD\ НЕ НАЙДЕНА.
    echo ВОЗМОЖНЫЕ ПРИЧИНЫ:
    echo   - СКЛОНИРОВАН НЕ ТОТ РЕПОЗИТОРИЙ ИЛИ ВЕТКА;
    echo   - ПАПКА BUILD\ СЛУЧАЙНО УДАЛЕНА;
    echo   - BUILD\ ПОПАЛА В .GITIGNORE.
    echo ВОССТАНОВИТЕ: git checkout -- build
    exit /b 1
)
if not exist build\version (
    echo ОШИБКА: ПАПКА BUILD\VERSION\ НЕ НАЙДЕНА.
    echo ВОССТАНОВИТЕ: git checkout -- build
    exit /b 1
)
if not exist build\compiler (
    echo ОШИБКА: ПАПКА BUILD\COMPILER\ НЕ НАЙДЕНА.
    echo ВОССТАНОВИТЕ: git checkout -- build
    exit /b 1
)
if not exist build\script (
    echo ОШИБКА: ПАПКА BUILD\SCRIPT\ НЕ НАЙДЕНА.
    echo ВОССТАНОВИТЕ: git checkout -- build
    exit /b 1
)

REM --- проверка всех ожидаемых файлов ---
for %%F in (
    build\version\MAJOR.txt
    build\version\MINOR.txt
    build\version\PATCH.txt
    build\version\RC.txt
    build\compiler\FLAG_STANDARD.txt
    build\compiler\FLAG_DEBUGGING.txt
    build\compiler\FLAG_OPTIMIZATION.txt
    build\compiler\FLAG_OTHER.txt
    build\compiler\FLAG_WARNINGS.txt
    build\compiler\FLAG_LINKING.txt
    build\script\pre_build.bat
    build\script\post_build.bat
) do (
    if not exist "%%F" (
        echo ОШИБКА: ФАЙЛ %%F НЕ НАЙДЕН.
        echo ВОССТАНОВИТЕ: git checkout -- build
        exit /b 1
    )
)

REM --- чтение версии с валидацией ---
set "MAJOR=0"
set "MINOR=0"
set "PATCH=0"
set "RC=0"
for %%V in (MAJOR MINOR PATCH RC) do (
    set /p %%V=<"build\version\%%V.txt"
    for /f "delims=0123456789" %%A in ("!%%V!") do (
        echo ОШИБКА: ФАЙЛ BUILD\VERSION\%%V.TXT СОДЕРЖИТ НЕ ЧИСЛО: "!%%V!"
        exit /b 1
    )
)
echo ТЕКУЩАЯ ВЕРСИЯ: %MAJOR%.%MINOR%.%PATCH%-RC.%RC%
echo.

REM --- чтение флагов (многострочные склеиваются) ---
for %%F in (STANDARD DEBUGGING OPTIMIZATION OTHER WARNINGS LINKING) do (
    set "FLAGS_%%F="
    for /f "usebackq delims=" %%A in ("build\compiler\FLAG_%%F.txt") do (
        set "FLAGS_%%F=!FLAGS_%%F! %%A"
    )
)

REM --- TOOLS.txt ---
if exist build\TOOLS.txt (
    set "TOOLS="
    for /f "usebackq delims=" %%A in ("build\TOOLS.txt") do (
        set "TOOLS=!TOOLS! %%A"
    )
    echo ТУЛЧЕЙН:!TOOLS!
    echo.
)

REM --- подготовка bin\ ---
if not exist bin (
    echo СОЗДАЮ ПАПКУ BIN\...
    mkdir bin
) else (
    echo УДАЛЯЮ ПАПКУ BIN\...
    rmdir /s /q bin
    echo СОЗДАЮ ПАПКУ BIN\...
    mkdir bin
)
echo.

REM --- pre_build: проверка фреймворка ---
call build\script\pre_build.bat %GUI%
if errorlevel 1 exit /b 1
echo.

REM --- проверка исходников GUI ---
if /i "%GUI%"=="GTK" (
    if not exist gui\gtk\app.cpp (
        echo ОШИБКА: ФАЙЛ GUI\GTK\APP.CPP НЕ НАЙДЕН.
        exit /b 1
    )
    if not exist gui\gtk\app.hpp (
        echo ОШИБКА: ФАЙЛ GUI\GTK\APP.HPP НЕ НАЙДЕН.
        exit /b 1
    )
) else (
    if not exist gui\qt\app.cpp (
        echo ОШИБКА: ФАЙЛ GUI\QT\APP.CPP НЕ НАЙДЕН.
        exit /b 1
    )
    if not exist gui\qt\app.hpp (
        echo ОШИБКА: ФАЙЛ GUI\QT\APP.HPP НЕ НАЙДЕН.
        exit /b 1
    )
)

REM --- выбор источников и флагов GUI ---
set "SRC=main.cpp"
set "LIBS="
set "INC="
set "DEF="

if /i "%GUI%"=="GTK" (
    set "SRC=%SRC% gui\gtk\app.cpp"
    for /f "delims=" %%I in ('pkg-config --cflags gtk4') do set "INC=%%I"
    for /f "delims=" %%I in ('pkg-config --libs gtk4') do set "LIBS=%%I"
    set "DEF=-DUSE_GTK"
) else (
    set "SRC=%SRC% gui\qt\app.cpp"
    set "QT_DIR=C:\msys64\mingw64"
    if exist "C:\msys64\ucrt64\include\qt6" set "QT_DIR=C:\msys64\ucrt64"
    set "INC=-I%QT_DIR%\include\qt6 -I%QT_DIR%\include\qt6\QtWidgets -I%QT_DIR%\include\qt6\QtGui -I%QT_DIR%\include\qt6\QtCore"
    set "LIBS=-L%QT_DIR%\lib -lQt6Widgets -lQt6Gui -lQt6Core"
    set "DEF=-DUSE_QT"
)

echo ФЛАГИ: %FLAGS_STANDARD% %FLAGS_DEBUGGING% %FLAGS_OPTIMIZATION% %FLAGS_OTHER% %FLAGS_WARNINGS% %FLAGS_LINKING%
echo GUI: %GUI%
echo КОМПИЛЯЦИЯ...

g++ %DEF% ^
    %FLAGS_STANDARD% %FLAGS_DEBUGGING% %FLAGS_OPTIMIZATION% %FLAGS_OTHER% %FLAGS_WARNINGS% ^
    %INC% ^
    %SRC% ^
    %LIBS% %FLAGS_LINKING% ^
    -o bin\main.exe
if errorlevel 1 (
    echo СБОРКА ПРОВАЛЕНА.
    exit /b 1
)
echo СБОРКА ЗАВЕРШЕНА УСПЕШНО.
echo.

REM --- запуск ---
echo ЗАПУСК ПРОГРАММЫ...
.\bin\main.exe
set "ERROR_COD=%errorlevel%"
echo ПРОГРАММА ЗАВЕРШЕНА.
echo КОД ЗАВЕРШЕНИЯ: %ERROR_COD%
echo.

REM --- инкремент RC ---
set /a RC+=1
> build\version\RC.txt echo %RC%

REM --- git commit ---
if not "%ERROR_COD%"=="0" goto :skip_git

set "HAS_CHANGES="
for /f "delims=" %%i in ('git status --porcelain ^| findstr /v /c:"build/version/RC.txt"') do set "HAS_CHANGES=1"
if not defined HAS_CHANGES (
    echo ИЗМЕНЕНИЙ НЕТ ^(ОБНОВЛЁН ТОЛЬКО RC^).
    goto :skip_git
)

echo ОБНАРУЖЕНЫ ИЗМЕНЕНИЯ. СОЗДАЮ КОММИТ...
git add -A
if errorlevel 1 (
    echo GIT ADD ПРОВАЛЕН.
    goto :skip_git
)

for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value 2^>nul') do set "DT=%%I"
set "DT=%DT:~0,4%-%DT:~4,2%-%DT:~6,2% %DT:~8,2%:%DT:~10,2%:%DT:~12,2%"

git commit -m "Автосборка: %GUI% %MAJOR%.%MINOR%.%PATCH%-RC.%RC% (%DT%)"
if errorlevel 1 (
    echo GIT COMMIT ПРОВАЛЕН.
) else (
    echo GIT COMMIT УСПЕШЕН.
)

:skip_git
call build\script\post_build.bat
endlocal & exit /b %ERROR_COD%