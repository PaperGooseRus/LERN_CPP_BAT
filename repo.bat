@echo off
setlocal enabledelayedexpansion

REM --- сохранение текущей кодовой страницы ---
for /f "tokens=2 delims=:" %%A in ('chcp') do set "OLDCP=%%A"
set "OLDCP=%OLDCP: =%"
chcp 65001 >nul
cls

REM --- аргументы ---
set "LOG_N=30"
set "TODO_FILE=TODO.md"
set "QUIET="
set "STATUS_MAX=20"

:parse_args
if "%~1"=="" goto :args_done
if /i "%~1"=="-n" ( set "LOG_N=%~2" & shift & shift & goto :parse_args )
if /i "%~1"=="-t" ( set "TODO_FILE=%~2" & shift & shift & goto :parse_args )
if /i "%~1"=="-q" ( set "QUIET=1" & shift & goto :parse_args )
if /i "%~1"=="-h" (
    echo ИСПОЛЬЗОВАНИЕ: status.bat [-n ЧИСЛО] [-t ФАЙЛ] [-q] [-h]
    chcp %OLDCP% >nul
    exit /b 0
)
echo НЕИЗВЕСТНЫЙ АРГУМЕНТ: %~1
chcp %OLDCP% >nul
exit /b 1
:args_done

echo ============================================================
echo  СТАТУС ПРОЕКТА
echo ============================================================
echo.

git rev-parse --is-inside-work-tree >nul 2>&1
if errorlevel 1 (
    echo ОШИБКА: ТЕКУЩАЯ ПАПКА НЕ ЯВЛЯЕТСЯ GIT-РЕПОЗИТОРИЕМ.
    chcp %OLDCP% >nul
    exit /b 1
)

REM ============================================================
REM 1. TODO
REM ============================================================
echo [1] ЗАДАЧИ ИЗ %TODO_FILE%:
echo ------------------------------------------------------------

set "TASK_TOTAL=0"
set "TASK_DONE=0"
set "TASK_NUM=0"

if not exist "%TODO_FILE%" (
    echo ФАЙЛ %TODO_FILE% НЕ НАЙДЕН.
    goto :section_status
)

for /f "usebackq delims=" %%T in ("%TODO_FILE%") do (
    set "LINE=%%T"
    if not "!LINE!"=="" (
        if not "!LINE:~0,1!"=="#" (
            set /a TASK_TOTAL+=1
            set /a TASK_NUM+=1
            set "DONE=0"
            if "!LINE:~0,3!"=="- [x]" set "DONE=1"
            if "!LINE:~0,3!"=="- [X]" set "DONE=1"
            if "!LINE:~0,3!"=="* [x]" set "DONE=1"
            if "!LINE:~0,3!"=="* [X]" set "DONE=1"
            if "!DONE!"=="1" (
                set /a TASK_DONE+=1
                echo   [!TASK_NUM!] [X] !LINE!
            ) else (
                echo   [!TASK_NUM!] [ ] !LINE!
            )
        )
    )
)

if !TASK_TOTAL! EQU 0 (
    echo В %TODO_FILE% НЕТ ЗАДАЧ.
) else (
    set /a TASK_LEFT=TASK_TOTAL-TASK_DONE
    echo.
    echo ВСЕГО: !TASK_TOTAL!  ВЫПОЛНЕНО: !TASK_DONE!  ОСТАЛОСЬ: !TASK_LEFT!
)
echo.

:section_status
REM ============================================================
REM 2. СТАТУС
REM ============================================================
echo [2] СТАТУС РЕПОЗИТОРИЯ:
echo ------------------------------------------------------------

for /f "delims=" %%B in ('git branch --show-current') do set "BRANCH=%%B"
for /f "delims=" %%U in ('git rev-parse --abbrev-ref --symbolic-full-name @{u} 2^>nul') do set "UPSTREAM=%%U"

echo ВЕТКА: !BRANCH!
if defined UPSTREAM (
    for /f "tokens=1,2" %%A in ('git rev-list --left-right --count HEAD...@{u} 2^>nul') do (
        echo UPSTREAM: !UPSTREAM! ^(AHEAD=%%A BEHIND=%%B^)
    )
) else (
    echo UPSTREAM: НЕ НАСТРОЕН
)
echo.

REM --- файлы с лимитом ---
set "STATUS_COUNT=0"
set "STATUS_SHOWN=0"
for /f "delims=" %%L in ('git status --porcelain') do (
    set /a STATUS_COUNT+=1
    if !STATUS_COUNT! LEQ %STATUS_MAX% (
        echo %%L
        set /a STATUS_SHOWN+=1
    )
)
if !STATUS_COUNT! GTR %STATUS_MAX% (
    echo ... И ЕЩЁ !STATUS_COUNT! ФАЙЛОВ ^(ПОКАЗАНО %STATUS_MAX%^)
)
echo.

REM --- точная сводка ---
set "MODIFIED=0"
set "STAGED=0"
set "UNTRACKED=0"
for /f "tokens=1" %%A in ('git diff --numstat') do set /a MODIFIED+=1
for /f "tokens=1" %%A in ('git diff --cached --numstat') do set /a STAGED+=1
for /f "delims=" %%A in ('git ls-files --others --exclude-standard') do set /a UNTRACKED+=1
echo СВОДКА: В РАБОЧЕЙ ДИРЕКТОРИИ=!MODIFIED! В ИНДЕКСЕ=!STAGED! НЕОТСЛЕЖИВАЕМЫХ=!UNTRACKED!
echo.

REM ============================================================
REM 3. ГРАФ
REM ============================================================
if defined QUIET goto :section_end

echo [3] ГРАФ КОММИТОВ (последние %LOG_N%, с ветвлениями):
echo ------------------------------------------------------------
echo.

git rev-parse --verify HEAD >nul 2>&1
if errorlevel 1 (
    echo РЕПОЗИТОРИЙ ПОКА НЕ ИМЕЕТ КОММИТОВ.
    goto :section_end
)

git log ^
    --graph ^
    --date=short ^
    --decorate=short ^
    --pretty=format:"%%C(yellow)%%h%%Creset %%C(blue)%%ad%%Creset %%C(green)%%an%%Creset %%s%%C(auto)%%d%%Creset" ^
    -n %LOG_N%
echo.
echo.

:section_end
echo ============================================================
echo  КОНЕЦ ОТЧЁТА
echo ============================================================

REM --- код возврата ---
set "EXIT_CODE=0"
if !TASK_LEFT! GTR 0 set "EXIT_CODE=1"
if !MODIFIED! GTR 0 set "EXIT_CODE=2"
if !TASK_LEFT! GTR 0 if !MODIFIED! GTR 0 set "EXIT_CODE=3"

chcp %OLDCP% >nul
endlocal & exit /b %EXIT_CODE%