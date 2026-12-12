@echo off
call "%~dp0..\..\main.bat" doctor %*
exit /b %errorlevel%
