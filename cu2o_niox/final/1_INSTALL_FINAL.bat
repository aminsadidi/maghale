@echo off
REM Copies the adaptive-mesh .def files (CNm_*) and CN_final.script into SCAPS (needs admin rights)
net session >nul 2>&1
if errorlevel 1 (
  echo Asking for administrator rights ... click Yes
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
cd /d "%~dp0"
powershell -NoProfile -Command "$d='C:\Program Files (x86)\Scaps3306'; if(Test-Path scaps_path.txt){$d=(Get-Content scaps_path.txt | Select-Object -First 1).Trim()}; $n=(Get-ChildItem (Join-Path $d 'def') -Filter 'CNd_*.def').Count; if($n -lt 412){Write-Host ('def files found: ' + $n + ' - run 1_INSTALL.bat of the main package first'); exit 1}; Copy-Item def\CNm_*.def (Join-Path $d 'def') -Force; Copy-Item def\CN_final.script (Join-Path $d 'script') -Force; $m=(Get-ChildItem (Join-Path $d 'def') -Filter 'CNm_*.def').Count; Write-Host ('Installed into ' + $d + '   new def files: ' + $m + ' (expected 52)'); if($m -lt 52){exit 1}"
if errorlevel 1 ( echo [ERROR] take a screenshot of this window & pause & exit /b 1 )
echo.
echo DONE. In SCAPS (Run as administrator): Script set-up -^> CN_final.script -^> Execute script   (about 53 minutes)
echo If SCAPS freezes on one run for more than 5 minutes, close it and run 2_COLLECT_FINAL.bat
pause
