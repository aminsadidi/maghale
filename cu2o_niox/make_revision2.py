"""
Continuation of the revision package. Run 1 (2026-12-17) finished the 76 OPT runs and stopped at the first run with
tunnelling switched on. This script re-orders the 804 runs that are left: AB, IFX, SEN, MC, RTY (no tunnelling)
first, all tunnelling runs (TUN, and RTY copies of TUN) last. It uses the CNz_*.def files already installed by
1_INSTALL_REVISION.bat, so only a new script and bats are sent.
usage: python make_revision2.py -> revision2/
"""
import csv, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "revision2")
man = list(csv.DictReader(open(os.path.join(HERE, "revision", "run_manifest_revision.csv"), encoding="utf-8")))
todo = [r for r in man if r["study"] != "OPT"]
tun = lambda r: r["tag"].startswith("TUN") or r["tag"].startswith("RTY_TUN")
order = {"AB": 0, "IFX": 1, "SEN": 2, "MC": 3, "RTY": 4}
first = sorted([r for r in todo if not tun(r)], key=lambda r: (order[r["study"]], int(r["run"])))
last = [r for r in todo if tun(r)]
last = [r for r in last if r["study"] == "TUN"] + [r for r in last if r["study"] == "RTY"]
L = ["// Cu2O/NiOx revision, part 2: runs left after part 1 (tunnelling runs last)", "set errorhandling.overwritefile"]
sec = None
for r in first + last:
    s = "TUN" if tun(r) else r["study"]
    if s != sec:
        sec = s
        L.append(f"// ===== {s}")
    L += ["clear all", "set errorhandling.overwritefile", "clear actions", "action light",
          "action workingpoint.temperature 300", "action iv.doiv", "action iv.startv 0", "action iv.stopv 1.4",
          "action iv.increment 0.01", "action iv.stopaftervoc 1", f"load definitionfile {r['def_file']}",
          "calculate singleshot", f"save results.iv {r['file']}"]
L.append(f"// ===== finished: {len(first) + len(last)} runs")
if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)
open(os.path.join(OUT, "CN_revision2.script"), "w", newline="", encoding="ascii").write("\r\n".join(L) + "\r\n")
N = len(first) + len(last)
src = os.path.join(HERE, "revision")
for a, b in (("1_INSTALL_REVISION.bat", "1_INSTALL_REVISION2.bat"), ("2_COLLECT_REVISION.bat", "2_COLLECT_REVISION2.bat"),
             ("3_PROGRESS_REVISION.bat", "3_PROGRESS_REVISION2.bat"), ("4_RESUME_REVISION.bat", "4_RESUME_REVISION2.bat")):
    t = open(os.path.join(src, a), newline="", encoding="ascii").read()
    if a.startswith("1_"):
        t = ("@echo off\r\nREM Copies CN_revision2.script into the SCAPS script folder (the CNz_*.def files are already there)\r\n"
             "net session >nul 2>&1\r\nif errorlevel 1 (\r\n  powershell -NoProfile -Command \"Start-Process -FilePath '%~f0' -Verb RunAs\"\r\n  exit /b\r\n)\r\n"
             "cd /d \"%~dp0\"\r\n"
             "powershell -NoProfile -Command \"$d='C:\\Program Files (x86)\\Scaps3306'; if(Test-Path scaps_path.txt){$d=(Get-Content scaps_path.txt | Select-Object -First 1).Trim()}; "
             "$m=(Get-ChildItem (Join-Path $d 'def') -Filter 'CNz_*.def').Count; if($m -lt 880){Write-Host ('CNz def files found: ' + $m + ' of 880 - run 1_INSTALL_REVISION.bat of the first package again'); exit 1}; "
             "Copy-Item CN_revision2.script (Join-Path $d 'script') -Force; Write-Host ('Installed into ' + $d)\"\r\n"
             "if errorlevel 1 ( echo [ERROR] take a screenshot of this window & pause & exit /b 1 )\r\n"
             f"echo DONE. In SCAPS (Run as administrator): Script set-up -^> CN_revision2.script -^> Execute script   ({N} runs)\r\n"
             "echo The tunnelling runs are at the end. If SCAPS freezes or shows an error there, close it and run 2_COLLECT_REVISION2.bat\r\npause\r\n")
    else:
        t = t.replace("880", str(N)).replace("CN_revision.script", "CN_revision2.script").replace(
            "CN_revision_resume.script", "CN_revision2_resume.script").replace("CN_revision_results.zip", "CN_revision2_results.zip")
    open(os.path.join(OUT, b), "w", newline="", encoding="ascii").write(t)
open(os.path.join(OUT, "README_fa.txt"), "w", encoding="utf-8").write(
    "بخش دوم اجراهای اصلاحی (" + str(N) + " اجرا)\n"
    "۱- 1_INSTALL_REVISION2.bat را اجرا کن (فایل‌های def قبلاً نصب شده‌اند و فقط اسکریپت جدید کپی می‌شود).\n"
    "۲- SCAPS با Run as administrator: Script set-up -> CN_revision2.script -> Execute script\n"
    "۳- اجراهای تونل‌زنی در آخر اسکریپت‌اند. اگر SCAPS آنجا گیر کرد یا پیام خطا داد، از پیام خطا عکس بگیر، SCAPS را ببند و\n"
    "   2_COLLECT_REVISION2.bat را بزن.\n"
    "۴- فایل CN_revision2_results.zip را بفرست.\n")
print(N, "runs;", len(first), "without tunnelling,", len(last), "with tunnelling")
