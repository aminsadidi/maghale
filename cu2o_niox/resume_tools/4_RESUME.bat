@echo off
REM Makes CN_resume.script with only the runs that are not finished yet (needs admin to write into SCAPS)
net session >nul 2>&1
if errorlevel 1 (
  echo Asking for administrator rights ... click Yes
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0resume.ps1"
if errorlevel 1 ( echo [ERROR] take a screenshot of this window & pause & exit /b 1 )
echo.
echo DONE. In SCAPS (Run as administrator): Script set-up -^> CN_resume.script -^> Execute script
pause
