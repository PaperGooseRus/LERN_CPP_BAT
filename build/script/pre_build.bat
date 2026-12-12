@echo off
setlocal enabledelayedexpansion

REM pre_build.bat
REM Аргумент %1: WINAPI или GTK

set "GUI=%~1"
if "%GUI%"=="" (
    echo ОШИБКА: НЕ УКАЗАН GUI ^(WINAPI ИЛИ GTK^).
    exit /b 1
)

REM --- информация о тулчейне ---
if exist "build\TOOLS.txt" (
    set "TOOLS="
    for /f "usebackq delims=" %%A in ("build\TOOLS.txt") do (
        set "TOOLS=!TOOLS! %%A"
    )
    echo ТУЛЧЕЙН:!TOOLS!
)

if /i "%GUI%"=="GTK" (
    echo ПРОВЕРКА GTK4 ЧЕРЕЗ PKG-CONFIG...
    where pkg-config >nul 2>&1
    if errorlevel 1 (
        echo ОШИБКА: PKG-CONFIG НЕ НАЙДЕН В PATH.
        exit /b 1
    )
    pkg-config --exists gtk4
    if errorlevel 1 (
        echo ОШИБКА: GTK4 НЕ НАЙДЕН ^(PKG-CONFIG НЕ ВИДИТ GTK4^).
        echo УСТАНОВИТЕ: pacman -S mingw-w64-ucrt-x86_64-gtk4
        exit /b 1
    )
    echo GTK4 НАЙДЕН.
    exit /b 0
)

if /i "%GUI%"=="WINAPI" (
    echo ПРОВЕРКА WINAPI...
    where g++ >nul 2>&1
    if errorlevel 1 exit /b 1
    REM Проверяем заголовок без создания EXE в проекте.
    echo #include ^<windows.h^> | g++ -x c++ -fsyntax-only -
    if errorlevel 1 exit /b 1
    echo WINAPI НАЙДЕН.
    exit /b 0
)

echo ОШИБКА: НЕИЗВЕСТНЫЙ GUI "%GUI%".
exit /b 1