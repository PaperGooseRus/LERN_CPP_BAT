@echo off
call "%~dp0main.bat" check %*
exit /b %errorlevel%
