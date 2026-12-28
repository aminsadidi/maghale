@echo off
REM Copies the revision .def files (CNz_*) and CN_revision.script into SCAPS (needs admin rights)
net session >nul 2>&1
if errorlevel 1 (
  echo Asking for administrator rights ... click Yes
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
cd /d "%~dp0"
powershell -NoProfile -Command "$d='C:\Program Files (x86)\Scaps3306'; if(Test-Path scaps_path.txt){$d=(Get-Content scaps_path.txt | Select-Object -First 1).Trim()}; if(-not (Test-Path (Join-Path $d 'def'))){$s=Get-ChildItem -Path C:\,D:\ -Filter 'scaps*.exe' -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1; if(-not $s){Write-Host 'SCAPS NOT FOUND'; exit 1}; $d=$s.DirectoryName}; Set-Content -Path scaps_path.txt -Value $d; New-Item -ItemType Directory -Force -Path (Join-Path $d 'script') | Out-Null; Copy-Item def\CNz_*.def (Join-Path $d 'def') -Force; Copy-Item def\CN_revision.script (Join-Path $d 'script') -Force; $m=(Get-ChildItem (Join-Path $d 'def') -Filter 'CNz_*.def').Count; Write-Host ('Installed into ' + $d + '   def files: ' + $m + ' (expected 880)'); if($m -lt 880){exit 1}"
if errorlevel 1 ( echo [ERROR] take a screenshot of this window & pause & exit /b 1 )
echo.
echo DONE. In SCAPS (Run as administrator): Script set-up -^> CN_revision.script -^> Execute script
echo 880 runs, about 1.2-2.2 hours. Set Windows to never sleep. Check progress with 3_PROGRESS_REVISION.bat
echo If SCAPS freezes on one run for more than 5 minutes, close it, run 4_RESUME_REVISION.bat
pause
