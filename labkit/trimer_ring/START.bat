@echo off
rem START.bat - menu of the BEM lab kit (MATLAB + MNPBEM17). Everything resumes: run again after a restart, finished work is kept.
cd /d "%~dp0"
:menu
cls
echo ==================================================================
echo   maghale BEM lab kit  -  supervisor's PC  (MATLAB + MNPBEM17)
echo ==================================================================
echo   1  ALL (recommended): paper-1 checks, then the ring-trimer campaign   ~3-5 days
echo   2  paper-1 checks only (single rod + dimer, fine meshes)              ~1 day
echo   3  ring-trimer campaign, both bands 1320 + 1550 nm                    ~2-4 days
echo   4  ring-trimer quick look, 1550 nm only                               ~half a day
echo   5  10-minute test (checks MATLAB, MNPBEM and this kit)
echo   6  show progress
echo   7  pack the results now (zip to send)
echo   0  exit
echo ------------------------------------------------------------------
choice /c 12345670 /n /m "Choose 1-7 (0 = exit): "
if errorlevel 8 goto :eof
if errorlevel 7 goto pack
if errorlevel 6 goto status
if errorlevel 5 (call RUN_TRIMER.bat test & goto menu)
if errorlevel 4 (call RUN_TRIMER.bat quick & goto menu)
if errorlevel 3 (call RUN_TRIMER.bat full & goto menu)
if errorlevel 2 (call RUN_TRIMER.bat paper1 & goto menu)
if errorlevel 1 (call RUN_TRIMER.bat all & goto menu)
goto menu
:status
call STATUS.bat
goto menu
:pack
set "Z=results_now_%DATE:~-4%%DATE:~3,2%%DATE:~0,2%_%RANDOM%.zip"
powershell -NoProfile -Command "$p = @('results','summary','logs') | Where-Object { Test-Path $_ }; if ($p) { Compress-Archive -Path $p -DestinationPath '%Z%' -Force; Write-Host 'packed: %Z%' } else { Write-Host 'nothing to pack yet' }"
pause
goto menu
