@echo off
setlocal enabledelayedexpansion

cls

echo BUILDING...
echo.

if not exist bin (
    echo CREATING DIR bin\...
    mkdir bin
) else (
    echo DELETE DIR bin\...
    rmdir /s /q bin
    echo CREATING DIR bin\...
    mkdir bin
)
echo.

set "MAJOR=0"
set "MINOR=0"
set "PATCH=0"
set "RC=0"
if not exist build (
    echo ERROR STRUCTURE PROJECT: DIR build\ NOT FOUND!
    exit /b 1
) else (
    if exist build\MAJOR set /p MAJOR=<build\MAJOR
    if exist build\MINOR set /p MINOR=<build\MINOR
    if exist build\PATCH set /p PATCH=<build\PATCH
    if exist build\RC    set /p RC=<build\RC
)
echo CURRENT VERSION: %MAJOR%.%MINOR%.%PATCH%-RC.%RC%
echo.

echo BUILD...
g++ ^
    -std=c++17 ^
    main.cpp ^
    -Os ^
    -o ^
    bin\main.exe
if errorlevel 1 (
    echo BUILD FAILED
    exit /b 1
)
echo BUILD IS COMPLIT
echo.

echo SATRT PROGRAM
.\bin\main.exe
set "ERROR_COD=%errorlevel%"
echo PROGRAM STOP
echo ERROR COD: %ERROR_COD%
set /a RC+=1
> build\RC echo %RC%
echo.

if not "%ERROR_COD%"=="0" goto :skip_git
set "HAS_CHANGES="
for /f "delims=" %%i in ('git status --porcelain ^| findstr /v /c:"build/RC"') do set "HAS_CHANGES=1"
if not defined HAS_CHANGES (
    echo NO CHANGES TO COMMIT ^(only RC updated^).
    goto :skip_git
)
echo CHANGES DETECTED. COMMITTING...
git add -A
git commit -m "Auto-build: version %MAJOR%.%MINOR%.%PATCH%-RC.%RC%"
if errorlevel 1 (
    echo GIT COMMIT FAILED.
) else (
    echo GIT COMMIT SUCCESSFUL.
)
:skip_git

endlocal