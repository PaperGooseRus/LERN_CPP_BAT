@echo off
setlocal enabledelayedexpansion

REM pre_build.bat
REM Аргумент %1: QT или GTK

set "GUI=%~1"
if "%GUI%"=="" (
    echo ОШИБКА: НЕ УКАЗАН GUI ^(QT ИЛИ GTK^).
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

if /i "%GUI%"=="QT" (
    echo ПРОВЕРКА QT6...
    where qmake6 >nul 2>&1
    if not errorlevel 1 (
        echo QT6 НАЙДЕН ^(QMAKE6 В PATH^).
        exit /b 0
    )
    if exist "C:\msys64\mingw64\include\qt6\QtWidgets\QApplication" (
        echo QT6 НАЙДЕН ^(ЗАГОЛОВКИ MSYS2 MINGW64^).
        exit /b 0
    )
    if exist "C:\msys64\ucrt64\include\qt6\QtWidgets\QApplication" (
        echo QT6 НАЙДЕН ^(ЗАГОЛОВКИ MSYS2 UCRT64^).
        exit /b 0
    )
    echo ОШИБКА: QT6 НЕ НАЙДЕН.
    echo УСТАНОВИТЕ: pacman -S mingw-w64-x86_64-qt6-base
    exit /b 1
)

echo ОШИБКА: НЕИЗВЕСТНЫЙ GUI "%GUI%".
exit /b 1