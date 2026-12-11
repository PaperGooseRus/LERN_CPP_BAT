@echo off
setlocal

REM post_build.bat

if exist *.o del /q *.o >nul 2>&1
if exist *.obj del /q *.obj >nul 2>&1
if exist build\build.log del /q build\build.log >nul 2>&1

echo [POST_BUILD] ОЧИСТКА ЗАВЕРШЕНА.

endlocal & exit /b 0