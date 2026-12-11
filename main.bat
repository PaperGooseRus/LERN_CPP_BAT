@echo off
setlocal enabledelayedexpansion

REM --- переключение на UTF-8 для корректного вывода русского текста ---
chcp 65001 >nul

cls

echo СБОРКА...
echo.

REM --- проверка зависимостей ---
where g++ >nul 2>&1 || (echo ОШИБКА: G++ НЕ НАЙДЕН В PATH.& exit /b 1)
where git >nul 2>&1 || (echo ОШИБКА: GIT НЕ НАЙДЕН В PATH.& exit /b 1)

if not exist main.cpp (
    echo ОШИБКА: ФАЙЛ MAIN.CPP НЕ НАЙДЕН.
    exit /b 1
)

REM --- первая философия: build\ — часть репозитория, её отсутствие = ошибка ---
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

REM --- проверка наличия всех файлов версии и флагов ---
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
) do (
    if not exist "%%F" (
        echo ОШИБКА: ФАЙЛ %%F НЕ НАЙДЕН.
        echo ВОССТАНОВИТЕ: git checkout -- build
        exit /b 1
    )
)

REM --- чтение версии ---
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

REM --- чтение флагов компиляции (многострочные склеиваются в одну строку) ---
for %%F in (STANDARD DEBUGGING OPTIMIZATION OTHER WARNINGS LINKING) do (
    set "FLAGS_%%F="
    for /f "usebackq delims=" %%A in ("build\compiler\FLAG_%%F.txt") do (
        set "FLAGS_%%F=!FLAGS_%%F! %%A"
    )
)

REM --- информация о тулчейне (для лога, в сборке не участвует) ---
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

echo КОМПИЛЯЦИЯ...
echo ФЛАГИ: %FLAGS_STANDARD% %FLAGS_DEBUGGING% %FLAGS_OPTIMIZATION% %FLAGS_OTHER% %FLAGS_WARNINGS% %FLAGS_LINKING%
g++ %FLAGS_STANDARD% %FLAGS_DEBUGGING% %FLAGS_OPTIMIZATION% %FLAGS_OTHER% %FLAGS_WARNINGS% main.cpp %FLAGS_LINKING% -o bin\main.exe
if errorlevel 1 (
    echo СБОРКА ПРОВАЛЕНА.
    exit /b 1
)
echo СБОРКА ЗАВЕРШЕНА УСПЕШНО.
echo.

echo ЗАПУСК ПРОГРАММЫ...
.\bin\main.exe
set "ERROR_COD=%errorlevel%"
echo ПРОГРАММА ЗАВЕРШЕНА.
echo КОД ЗАВЕРШЕНИЯ: %ERROR_COD%
echo.

set /a RC+=1
> build\version\RC.txt echo %RC%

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

git commit -m "Автосборка: версия %MAJOR%.%MINOR%.%PATCH%-RC.%RC% (%DT%)"
if errorlevel 1 (
    echo GIT COMMIT ПРОВАЛЕН.
) else (
    echo GIT COMMIT УСПЕШЕН.
)

:skip_git
endlocal & exit /b %ERROR_COD%