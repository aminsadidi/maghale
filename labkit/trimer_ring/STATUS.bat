@echo off
cd /d "%~dp0"
echo ===== STATUS =====
if exist logs\STATUS.txt type logs\STATUS.txt
echo.
echo ===== last lines of the log =====
powershell -NoProfile -Command "if (Test-Path 'logs\run_log.txt') { Get-Content 'logs\run_log.txt' -Tail 25 }"
pause
