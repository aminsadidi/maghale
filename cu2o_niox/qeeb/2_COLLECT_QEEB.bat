@echo off
REM Zips the rerun outputs (CN_Q_*) to CN_qeeb_results.zip next to this file
cd /d "%~dp0"
powershell -NoProfile -Command "$d='C:\Program Files (x86)\Scaps3306'; if(Test-Path scaps_path.txt){$d=(Get-Content scaps_path.txt | Select-Object -First 1).Trim()}; $f = @(Get-ChildItem -Path $d, (Join-Path $env:LOCALAPPDATA 'VirtualStore') -Recurse -Force -Include 'CN_Q_*' -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Group-Object Name | ForEach-Object { $_.Group[0] }); Write-Host ('files found: ' + $f.Count + ' of 20'); if ($f.Count -gt 0) { Compress-Archive -Path $f.FullName -DestinationPath (Join-Path (Get-Location) 'CN_qeeb_results.zip') -Force; $z = Get-Item 'CN_qeeb_results.zip'; Write-Host ('Created CN_qeeb_results.zip  MB: ' + [math]::Round($z.Length/1MB,1)) }"
pause
