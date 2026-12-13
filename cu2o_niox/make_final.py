"""
Last pass, one script (CN_final.script), in this order:
  1. QE at WF 5.1 (5 structures)
  2. J-V retry F: every J-V run still non-converged after the rerun, adaptive mesh + 0.005 V step (0 -> 1.4 V)
  3. energy bands, dark 0 V, WF 5.1 and 4.5 ('save results.eb' is in the script manual but not yet proven here)
  4. J-V retry D: same runs, adaptive mesh, sweep downward 1.4 -> 0 V (start from the forward / Voc side)
  5. QE at WF 4.5 (it returned no data and SCAPS hung after it twice: last on purpose)
Solver iteration limits are not script commands in SCAPS 3.3; the mesh switch is in the .def ('recalculate mesh').
usage: python make_final.py <rerun run_status.csv>   -> final/ ; outputs CN_X_<variant>_<tag>.<kind>
"""
import csv
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "final")
STRUCTS = ["CNA", "C", "NB", "NCB", "0"]


def acts(kind, variant, T="300"):
    if kind == "qe":
        return ["action light", "action workingpoint.temperature 300", "action qe.doqe", "action qe.startlambda 300",
                "action qe.stoplambda 900", "action qe.increment 10"]
    if kind == "eb":
        return ["action dark", "action workingpoint.temperature 300"]
    if variant == "F":
        return ["action light", f"action workingpoint.temperature {T}", "action iv.doiv", "action iv.startv 0",
                "action iv.stopv 1.4", "action iv.increment 0.005", "action iv.stopaftervoc 1"]
    return ["action light", f"action workingpoint.temperature {T}", "action iv.doiv", "action iv.startv 1.4",
            "action iv.stopv 0", "action iv.increment 0.01", "action iv.stopaftervoc 0"]


def main(status_csv):
    st = {r["file"]: r["status"] for r in csv.DictReader(open(status_csv, encoding="utf-8"))}
    rman = list(csv.DictReader(open(os.path.join(HERE, "rerun", "run_manifest_rerun.csv"), encoding="utf-8")))
    retry = [r for r in rman if r["kind"] == "iv" and st.get(r["file"]) != "ok"]
    man = list(csv.DictReader(open(os.path.join(HERE, "package", "run_manifest.csv"), encoding="utf-8")))
    qbase = {r["def_file"]: r for r in man if r["kind"] == "qe"}
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "def"))
    # adaptive-mesh copies of the defs the retries need (CNm_*), everything else unchanged
    mdefs = {}
    for r in retry:
        d = r["def_file"]
        if d in mdefs:
            continue
        txt = open(os.path.join(HERE, "package", "def", d), newline="", encoding="latin-1").read()
        assert "recalculate mesh :  0" in txt, d
        txt = txt.replace("recalculate mesh :  0", "recalculate mesh :  1")
        nd = "CNm_" + d[4:]
        open(os.path.join(OUT, "def", nd), "w", newline="", encoding="latin-1").write(txt)
        mdefs[d] = nd
    plan = [("qe", "Q", dict(qbase[f"CNd_{s}_WF510.def"], tag=f"QE_{s}_WF510")) for s in STRUCTS]
    plan += [("iv", "F", r) for r in retry]
    plan += [("eb", "B", dict(qbase[f"CNd_{s}_WF{wf}.def"], tag=f"EB_{s}_WF{wf}")) for wf in ("510", "450") for s in STRUCTS]
    plan += [("iv", "D", r) for r in retry]
    plan += [("qe", "Q", dict(qbase[f"CNd_{s}_WF450.def"], tag=f"QE_{s}_WF450")) for s in STRUCTS]
    L = ["// CN final pass: QE, bands, and last J-V retry with adaptive mesh (F: 0.005 V up, D: from 1.4 V down)",
         "set errorhandling.overwritefile"]
    rows = []
    sec = None
    for kind, var, r in plan:
        if (kind, var) != sec:
            sec = (kind, var)
            L.append(f"// ===== {kind} {var}")
        d = mdefs.get(r["def_file"], r["def_file"]) if kind == "iv" else r["def_file"]
        out = f"CN_X_{var}_{r['tag']}.{kind}"
        L += ["clear all", "set errorhandling.overwritefile", "clear actions"] + acts(kind, var, r.get("T") or "300")
        L.append(f"load definitionfile {d}")
        if kind == "iv":
            L += [s.strip() for s in r["sets"].split(";") if s.strip()]
        L += ["calculate singleshot", f"save results.{kind} {out}"]
        row = {k: v for k, v in r.items() if k not in ("orig_file",)}
        row.update(run=len(rows) + 1, kind=kind, file=out, variant=var, def_file=d,
                   study=r["study"] if kind == "iv" else kind.upper())
        rows.append(row)
    with open(os.path.join(OUT, "def", "CN_final.script"), "w", newline="", encoding="ascii") as fh:
        fh.write("\r\n".join(L) + "\r\n")
    keys = []
    for row in rows:
        keys += [k for k in row if k not in keys]
    with open(os.path.join(OUT, "run_manifest_final.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    n_m = len(mdefs)
    minutes = round(len(rows) * 9 / 60)
    install = r"""@echo off
REM Copies the adaptive-mesh .def files (CNm_*) and CN_final.script into SCAPS (needs admin rights)
net session >nul 2>&1
if errorlevel 1 (
  echo Asking for administrator rights ... click Yes
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
cd /d "%~dp0"
powershell -NoProfile -Command "$d='C:\Program Files (x86)\Scaps3306'; if(Test-Path scaps_path.txt){$d=(Get-Content scaps_path.txt | Select-Object -First 1).Trim()}; $n=(Get-ChildItem (Join-Path $d 'def') -Filter 'CNd_*.def').Count; if($n -lt 412){Write-Host ('def files found: ' + $n + ' - run 1_INSTALL.bat of the main package first'); exit 1}; Copy-Item def\CNm_*.def (Join-Path $d 'def') -Force; Copy-Item def\CN_final.script (Join-Path $d 'script') -Force; $m=(Get-ChildItem (Join-Path $d 'def') -Filter 'CNm_*.def').Count; Write-Host ('Installed into ' + $d + '   new def files: ' + $m + ' (expected %NM%)'); if($m -lt %NM%){exit 1}"
if errorlevel 1 ( echo [ERROR] send this window to Claude & pause & exit /b 1 )
echo.
echo DONE. In SCAPS (Run as administrator): Script set-up -^> CN_final.script -^> Execute script   (about %MIN% minutes)
echo If SCAPS freezes near the end (last QE runs), close it and run 2_COLLECT_FINAL.bat
pause
""".replace("%MIN%", str(minutes)).replace("%NM%", str(n_m))
    collect = r"""@echo off
REM Zips the outputs (CN_X_*) to CN_final_results.zip next to this file
cd /d "%~dp0"
powershell -NoProfile -Command "$d='C:\Program Files (x86)\Scaps3306'; if(Test-Path scaps_path.txt){$d=(Get-Content scaps_path.txt | Select-Object -First 1).Trim()}; $f = @(Get-ChildItem -Path $d, (Join-Path $env:LOCALAPPDATA 'VirtualStore') -Recurse -Force -Include 'CN_X_*' -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Group-Object Name | ForEach-Object { $_.Group[0] }); Write-Host ('files found: ' + $f.Count + ' of %N%'); if ($f.Count -gt 0) { Compress-Archive -Path $f.FullName -DestinationPath (Join-Path (Get-Location) 'CN_final_results.zip') -Force; $z = Get-Item 'CN_final_results.zip'; Write-Host ('Created CN_final_results.zip  MB: ' + [math]::Round($z.Length/1MB,1)) }"
pause
""".replace("%N%", str(len(rows)))
    for name, txt in (("1_INSTALL_FINAL.bat", install), ("2_COLLECT_FINAL.bat", collect)):
        with open(os.path.join(OUT, name), "w", newline="", encoding="ascii") as fh:
            fh.write(txt.replace("\n", "\r\n"))
    print(f"{len(rows)} runs ({len(retry)} J-V x 2, 10 QE, 10 bands), {n_m} adaptive-mesh defs, ~{minutes} min")


if __name__ == "__main__":
    main(sys.argv[1])
