@echo off
rem RUN_ENTANGLE.bat - one double-click: entanglement follow-up run (about one day). Nothing else to do.
rem It starts 4 minimized MATLAB windows, computes, and at the end puts results_entangle_<date>.zip on the Desktop.
rem If the PC restarts, double-click this file again: finished parts are kept.
cd /d "%~dp0"
rem End MATLAB processes left over from earlier runs of THIS kit only (command line contains tr_main); other MATLAB windows are not touched.
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.Name -like 'MATLAB*' -and $_.CommandLine -match 'tr_main' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"
call "%~dp0RUN_TRIMER.bat" entangle 4
