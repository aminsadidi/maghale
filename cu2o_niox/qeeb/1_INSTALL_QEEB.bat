@echo off
REM Copies CN_qeeb.script into SCAPS\script (the .def files are already there from 1_INSTALL.bat)
net session >nul 2>&1
if errorlevel 1 (
  echo Asking for administrator rights ... click Yes
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
cd /d "%~dp0"
powershell -NoProfile -Command "$d='C:\Program Files (x86)\Scaps3306'; if(Test-Path scaps_path.txt){$d=(Get-Content scaps_path.txt | Select-Object -First 1).Trim()}; $n=(Get-ChildItem (Join-Path $d 'def') -Filter 'CNd_*.def').Count; if($n -lt 412){Write-Host ('def files found: ' + $n + ' - run 1_INSTALL.bat of the main package first'); exit 1}; Copy-Item CN_qeeb.script (Join-Path $d 'script') -Force; Write-Host ('Installed CN_qeeb.script into ' + $d)"
if errorlevel 1 ( echo [ERROR] take a screenshot of this window & pause & exit /b 1 )
echo.
echo DONE. In SCAPS (Run as administrator): Script set-up -^> CN_qeeb.script -^> Execute script   (about 5 minutes; if it freezes on the last QE runs, close SCAPS and run 2_COLLECT_QEEB.bat)
pause
