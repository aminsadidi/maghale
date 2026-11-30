@echo off
rem RUN_TRIMER.bat - ring-trimer BEM campaign (MATLAB + MNPBEM17). Resumes automatically: if the PC restarts, run this file again.
rem   RUN_TRIMER.bat <mode>   mode = all, paper1, full, quick, test   (START.bat shows a menu)
rem   RUN_TRIMER.bat quick    first look, 1550 nm only (about half a day)
cd /d "%~dp0"
title ring trimer BEM - DO NOT CLOSE THIS WINDOW
if not exist "%~dp0logs" mkdir "%~dp0logs"
if exist "%~dp0logs\ERROR.txt" del "%~dp0logs\ERROR.txt"
set "ML="
for /f "delims=" %%i in ('where matlab 2^>nul') do if not defined ML set "ML=%%i"
if not defined ML for /d %%d in ("C:\Program Files\MATLAB\R20*") do if exist "%%d\bin\matlab.exe" set "ML=%%d\bin\matlab.exe"
if not defined ML (
  echo MATLAB was not found. Open MATLAB, go to this folder and type:  tr_main
  pause
  exit /b 1
)
set "MODE=%~1"
if "%MODE%"=="" set "MODE=full"
echo Using MATLAB: %ML%
echo Mode: %MODE%    Progress: logs\STATUS.txt and logs\run_log.txt  (or double-click STATUS.bat)
"%ML%" -nosplash -nodesktop -minimize -wait -logfile "%~dp0logs\matlab_console.txt" -r "try, cd('%~dp0'); tr_main('%MODE%'); catch e, disp(getReport(e)); fid = fopen(fullfile('%~dp0', 'logs', 'ERROR.txt'), 'w'); fprintf(fid, '%%s', getReport(e, 'extended', 'hyperlinks', 'off')); fclose(fid); end; exit"
echo.
if exist "%~dp0logs\ERROR.txt" (
  echo ===== PROBLEM: see logs\ERROR.txt and send a photo of it =====
) else (
  echo ===== FINISHED: send the file results_trimer_*.zip from this folder =====
)
pause
