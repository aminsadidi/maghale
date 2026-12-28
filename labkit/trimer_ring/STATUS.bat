@echo off
cd /d "%~dp0"
echo ===== STATUS (one line per parallel worker) =====
for %%f in (logs\STATUS_w*.txt) do type "%%f"
if exist logs\STATUS.txt type logs\STATUS.txt
echo.
echo ===== what each worker is computing right now (and since when) =====
for %%f in (logs\NOW_w*.txt) do type "%%f"
echo.
if exist logs\ERROR*.txt echo !!! an ERROR file exists in logs - send it !!!
echo ===== last lines of the log =====
powershell -NoProfile -Command "if (Test-Path 'logs\run_log.txt') { Get-Content 'logs\run_log.txt' -Tail 25 }"
echo.
if exist entangle\logs\run_log.txt (
  echo ===== ENTANGLEMENT RUN: status of each worker =====
  for %%f in (entangle\logs\STATUS_w*.txt) do type "%%f"
  echo ===== ENTANGLEMENT RUN: what each worker is computing =====
  for %%f in (entangle\logs\NOW_w*.txt) do type "%%f"
  echo ===== ENTANGLEMENT RUN: last lines of the log =====
  powershell -NoProfile -Command "Get-Content 'entangle\logs\run_log.txt' -Tail 15"
  echo.
)
echo ===== memory and MATLAB processes =====
powershell -NoProfile -Command "$m = Get-CimInstance Win32_OperatingSystem; '{0:N1} GB free of {1:N1} GB' -f ($m.FreePhysicalMemory/1MB), ($m.TotalVisibleMemorySize/1MB); (Get-Process MATLAB -ErrorAction SilentlyContinue | Measure-Object).Count.ToString() + ' MATLAB processes running'"
pause
