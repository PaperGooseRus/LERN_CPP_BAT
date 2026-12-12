@echo off
rem No deletion of artifacts or logs. Explicit report operation.
call "%~dp0..\..\main.bat" report %*
exit /b %errorlevel%
