@echo off
REM Copies CN_revision2.script into the SCAPS script folder (the CNz_*.def files are already there)
net session >nul 2>&1
if errorlevel 1 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
cd /d "%~dp0"
powershell -NoProfile -Command "$d='C:\Program Files (x86)\Scaps3306'; if(Test-Path scaps_path.txt){$d=(Get-Content scaps_path.txt | Select-Object -First 1).Trim()}; $m=(Get-ChildItem (Join-Path $d 'def') -Filter 'CNz_*.def').Count; if($m -lt 880){Write-Host ('CNz def files found: ' + $m + ' of 880 - run 1_INSTALL_REVISION.bat of the first package again'); exit 1}; Copy-Item CN_revision2.script (Join-Path $d 'script') -Force; Write-Host ('Installed into ' + $d)"
if errorlevel 1 ( echo [ERROR] take a screenshot of this window & pause & exit /b 1 )
echo DONE. In SCAPS (Run as administrator): Script set-up -^> CN_revision2.script -^> Execute script   (804 runs)
echo The tunnelling runs are at the end. If SCAPS freezes or shows an error there, close it and run 2_COLLECT_REVISION2.bat
pause
