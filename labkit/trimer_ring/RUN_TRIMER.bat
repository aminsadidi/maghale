@echo off
rem RUN_TRIMER.bat - BEM lab kit (MATLAB + MNPBEM17). Resumes automatically: if the PC restarts, run it again.
rem   RUN_TRIMER.bat <mode> [workers]   mode = all, paper1, full, quick, test   workers = parallel MATLAB processes (default 4)
rem   The workers share the jobs through lock files; a job is never computed twice. START.bat shows a menu.
cd /d "%~dp0"
title BEM lab kit - worker 1 - DO NOT CLOSE THIS WINDOW
if not exist "%~dp0logs" mkdir "%~dp0logs"
if exist "%~dp0logs\ERROR.txt" del "%~dp0logs\ERROR.txt"
del /q "%~dp0logs\STATUS_w*.txt" 2>nul
set "ML="
for /f "delims=" %%i in ('where matlab 2^>nul') do if not defined ML set "ML=%%i"
if not defined ML for /d %%d in ("C:\Program Files\MATLAB\R20*") do if exist "%%d\bin\matlab.exe" set "ML=%%d\bin\matlab.exe"
if not defined ML (
  echo MATLAB was not found. Open MATLAB, go to this folder and type:  tr_main
  pause
  exit /b 1
)
set "MODE=%~1"
if "%MODE%"=="" set "MODE=all"
set "NW=%~2"
if "%NW%"=="" set "NW=4"
if /i "%MODE%"=="test" set "NW=1"
echo Using MATLAB: %ML%
echo Mode: %MODE%   parallel workers: %NW%
echo Progress: STATUS.bat (or menu option 6). Each worker is a separate minimized MATLAB; do not close them.
for /l %%w in (2,1,%NW%) do (
  start "BEM worker %%w" /min "%ML%" -nosplash -nodesktop -minimize -logfile "%~dp0logs\matlab_console_w%%w.txt" -r "try, cd('%~dp0'); tr_main('%MODE%', %%w, %NW%); catch e, disp(getReport(e)); fid = fopen(fullfile('%~dp0', 'logs', 'ERROR_w%%w.txt'), 'w'); fprintf(fid, '%%s', getReport(e, 'extended', 'hyperlinks', 'off')); fclose(fid); end; exit"
  timeout /t 20 /nobreak >nul
)
"%ML%" -nosplash -nodesktop -minimize -wait -logfile "%~dp0logs\matlab_console.txt" -r "try, cd('%~dp0'); tr_main('%MODE%', 1, %NW%); catch e, disp(getReport(e)); fid = fopen(fullfile('%~dp0', 'logs', 'ERROR.txt'), 'w'); fprintf(fid, '%%s', getReport(e, 'extended', 'hyperlinks', 'off')); fclose(fid); end; exit"
echo.
if exist "%~dp0logs\ERROR.txt" (
  echo ===== PROBLEM: see logs\ERROR.txt and send a photo of it =====
) else (
  if /i "%MODE%"=="entangle" (
    echo ===== FINISHED. Please send the file results_entangle_*.zip - it is on the Desktop and in this folder =====
  ) else (
    echo ===== worker 1 FINISHED: the results zip is results_trimer_*.zip in this folder =====
  )
)
pause
