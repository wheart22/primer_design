@echo off
setlocal
title Primer Design Launcher
echo Starting Primer Design System...
echo.
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%~dp0start_primer_design.ps1"
set "ERR=%ERRORLEVEL%"
if not "%ERR%"=="0" (
  echo.
  echo Startup failed. Press any key to close.
  pause >nul
)
endlocal & exit /b %ERR%
