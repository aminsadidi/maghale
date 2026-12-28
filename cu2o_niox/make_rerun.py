"""
Second pass: retry every J-V run that did not converge in CN_study.script (voltage step 0.02 V instead of
0.01 V, which changes SCAPS's solution path) and run the QE / C-V / band blocks that were never reached.

usage: python make_rerun.py <run_status.csv from parse_results.py>
-> rerun/ : CN_rerun.script, run_manifest_rerun.csv, 1_INSTALL_RERUN.bat, 2_COLLECT_RERUN.bat
Uses the .def files already installed by 1_INSTALL.bat (same names). Outputs are CN_R_<tag>.<kind>.
"""
import csv
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "rerun")


def block(r, inc):
    kind, T = r["kind"], r["T"] or "300"
    L = ["clear all", "set errorhandling.overwritefile", "clear actions"]
    if kind == "iv":
        L += ["action light", f"action workingpoint.temperature {T}", "action iv.doiv", "action iv.startv 0",
              "action iv.stopv 1.4", f"action iv.increment {inc}", "action iv.stopaftervoc 1"]
    elif kind == "qe":
        L += ["action light", "action workingpoint.temperature 300", "action qe.doqe",
              "action qe.startlambda 300", "action qe.stoplambda 900", "action qe.increment 10"]
    elif kind == "cv":
        L += ["action dark", "action workingpoint.temperature 300", "action workingpoint.frequency 1000",
              "action cv.docv", "action cv.startv -0.5", "action cv.stopv 0.9", "action cv.increment 0.05"]
    else:
        L += ["action light", "action workingpoint.temperature 300"]
    L.append(f"load definitionfile {r['def_file']}")
    L += [s.strip() for s in r["sets"].split(";") if s.strip()]
    out = f"CN_R_{r['tag']}.{kind}"
    L += ["calculate singleshot", f"save results.{kind} {out}"]
    if kind == "cv":
        L.append("action workingpoint.frequency 1000000")
    return L, out


def main(status_csv):
    man = {r["file"]: r for r in csv.DictReader(open(os.path.join(HERE, "package", "run_manifest.csv"), encoding="utf-8"))}
    st = list(csv.DictReader(open(status_csv, encoding="utf-8")))
    bad = [man[s["file"]] for s in st if s["status"] in ("failed", "stopped_before_Voc", "missing")]
    # NiOx set A touching FAPbI3 never converges (2.54 eV spike); retry only in the chi and temperature studies
    skip = lambda r: r["struct"] in ("N", "NC") and r["nset"] == "A" and r["study"] not in ("CHI", "TT")
    iv = [r for r in bad if r["kind"] == "iv" and not skip(r)]
    cv = [r for r in bad if r["kind"] == "cv"]
    qe = [r for r in bad if r["kind"] == "qe"]
    qe = [r for r in qe if r["struct"] != "0"] + [r for r in qe if r["struct"] == "0"]   # QE of HTL-free hung once
    eb = [r for r in bad if r["kind"] == "eb"]
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    L = ["// CN rerun: non-converged J-V runs retried with 0.02 V step + missing QE / C-V / bands",
         "set errorhandling.overwritefile"]
    rows = []
    for group, name in ((iv, "J-V retry"), (cv, "C-V"), (qe, "QE"), (eb, "bands (optional)")):
        L.append(f"// ===== {name}: {len(group)} runs")
        for r in group:
            b, out = block(r, 0.02)
            L += b
            rows.append(dict(r, file=out, run=len(rows) + 1, orig_file=r["file"]))
    with open(os.path.join(OUT, "CN_rerun.script"), "w", newline="", encoding="ascii") as fh:
        fh.write("\r\n".join(L) + "\r\n")
    with open(os.path.join(OUT, "run_manifest_rerun.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    install = r"""@echo off
REM Copies CN_rerun.script into SCAPS\script (the .def files are already there from 1_INSTALL.bat)
net session >nul 2>&1
if errorlevel 1 (
  echo Asking for administrator rights ... click Yes
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
cd /d "%~dp0"
powershell -NoProfile -Command "$d='C:\Program Files (x86)\Scaps3306'; if(Test-Path scaps_path.txt){$d=(Get-Content scaps_path.txt | Select-Object -First 1).Trim()}; $n=(Get-ChildItem (Join-Path $d 'def') -Filter 'CNd_*.def').Count; if($n -lt 412){Write-Host ('def files found: ' + $n + ' - run 1_INSTALL.bat of the main package first'); exit 1}; Copy-Item CN_rerun.script (Join-Path $d 'script') -Force; Write-Host ('Installed CN_rerun.script into ' + $d)"
if errorlevel 1 ( echo [ERROR] take a screenshot of this window & pause & exit /b 1 )
echo.
echo DONE. In SCAPS (Run as administrator): Script set-up -^> CN_rerun.script -^> Execute script   (about %MIN% minutes)
pause
""".replace("%MIN%", str(round(len(rows) * 9 / 60)))
    collect = r"""@echo off
REM Zips the rerun outputs (CN_R_*) to CN_rerun_results.zip next to this file
cd /d "%~dp0"
powershell -NoProfile -Command "$d='C:\Program Files (x86)\Scaps3306'; if(Test-Path scaps_path.txt){$d=(Get-Content scaps_path.txt | Select-Object -First 1).Trim()}; $f = @(Get-ChildItem -Path $d, (Join-Path $env:LOCALAPPDATA 'VirtualStore') -Recurse -Force -Include 'CN_R_*' -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Group-Object Name | ForEach-Object { $_.Group[0] }); Write-Host ('files found: ' + $f.Count + ' of %N%'); if ($f.Count -gt 0) { Compress-Archive -Path $f.FullName -DestinationPath (Join-Path (Get-Location) 'CN_rerun_results.zip') -Force; $z = Get-Item 'CN_rerun_results.zip'; Write-Host ('Created CN_rerun_results.zip  MB: ' + [math]::Round($z.Length/1MB,1)) }"
pause
""".replace("%N%", str(len(rows)))
    for name, txt in (("1_INSTALL_RERUN.bat", install), ("2_COLLECT_RERUN.bat", collect)):
        with open(os.path.join(OUT, name), "w", newline="", encoding="ascii") as fh:
            fh.write(txt.replace("\n", "\r\n"))
    print(f"rerun: {len(iv)} J-V, {len(cv)} C-V, {len(qe)} QE, {len(eb)} bands = {len(rows)} runs")


if __name__ == "__main__":
    main(sys.argv[1])
