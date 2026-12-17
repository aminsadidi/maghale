@echo off
REM How many of the 804 revision runs are finished
cd /d "%~dp0"
powershell -NoProfile -Command "$d='C:\Program Files (x86)\Scaps3306'; if(Test-Path scaps_path.txt){$d=(Get-Content scaps_path.txt | Select-Object -First 1).Trim()}; $f = @(Get-ChildItem -Path $d, (Join-Path $env:LOCALAPPDATA 'VirtualStore') -Recurse -Force -Include 'CN_Z_*' -ErrorAction SilentlyContinue | Group-Object Name | ForEach-Object { $_.Group[0] } | Sort-Object LastWriteTime); $n=$f.Count; $t=804; Write-Host ('done: ' + $n + ' of ' + $t); if($n -gt 1){ $s=($f[-1].LastWriteTime-$f[0].LastWriteTime).TotalSeconds/($n-1); $m=[math]::Round($s*($t-$n)/60); Write-Host ('last: ' + $f[-1].Name + '  about ' + [math]::Floor($m/60) + ' h ' + ($m %% 60) + ' min left') }"
pause
