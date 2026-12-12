@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0" || exit /b 9
where python.exe >nul 2>&1
if errorlevel 1 (echo [FAIL] Python 3.10+ required. & popd & exit /b 3)
python.exe build\tools\bootstrap.py %*
set "RC=%errorlevel%"
popd
endlocal & exit /b %RC%
