@echo off
setlocal
title Primer Design Stopper
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%~dp0stop_primer_design.ps1"
set "ERR=%ERRORLEVEL%"
echo.
echo Press any key to close.
pause >nul
endlocal & exit /b %ERR%
