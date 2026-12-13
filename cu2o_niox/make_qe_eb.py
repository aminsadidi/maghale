"""
Third pass: QE and energy-band runs only (the QE of a low-WF structure returned no data and SCAPS then hung,
in both earlier scripts). Order: QE at WF 5.1 -> energy bands (dark, 0 V) -> QE at WF 4.5 last, HTL-free last.

usage: python make_qe_eb.py  -> qeeb/ : CN_qeeb.script, run_manifest_qeeb.csv, 1_INSTALL_QEEB.bat, 2_COLLECT_QEEB.bat
Uses the .def files installed by 1_INSTALL.bat. Outputs CN_Q_<tag>.<kind>; bat files adapted from rerun/.
"""
import csv
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "qeeb")
STRUCTS = ["CNA", "C", "NB", "NCB", "0"]
QE = ["action light", "action workingpoint.temperature 300", "action qe.doqe", "action qe.startlambda 300",
      "action qe.stoplambda 900", "action qe.increment 10"]
EB = ["action dark", "action workingpoint.temperature 300"]


def main():
    man = list(csv.DictReader(open(os.path.join(HERE, "package", "run_manifest.csv"), encoding="utf-8")))
    base = {r["def_file"]: r for r in man if r["kind"] == "qe"}
    plan = [("qe", s, "510") for s in STRUCTS] + [("eb", s, wf) for wf in ("510", "450") for s in STRUCTS] + \
           [("qe", s, "450") for s in STRUCTS]
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    L = ["// CN QE + energy bands (QE at low WF last: it returned no data before and SCAPS hung after it)",
         "set errorhandling.overwritefile"]
    rows = []
    for kind, s, wf in plan:
        d = f"CNd_{s}_WF{wf}.def"
        tag = f"{kind.upper()}_{s}_WF{wf}"
        out = f"CN_Q_{tag}.{kind}"
        L += ["clear all", "set errorhandling.overwritefile", "clear actions"] + (QE if kind == "qe" else EB)
        L += [f"load definitionfile {d}", "calculate singleshot", f"save results.{kind} {out}"]
        r = dict(base[d], run=len(rows) + 1, tag=tag, kind=kind, file=out, study=kind.upper())
        rows.append(r)
    with open(os.path.join(OUT, "CN_qeeb.script"), "w", newline="", encoding="ascii") as fh:
        fh.write("\r\n".join(L) + "\r\n")
    with open(os.path.join(OUT, "run_manifest_qeeb.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for src, dst in (("1_INSTALL_RERUN.bat", "1_INSTALL_QEEB.bat"), ("2_COLLECT_RERUN.bat", "2_COLLECT_QEEB.bat")):
        t = open(os.path.join(HERE, "rerun", src), newline="", encoding="ascii").read()
        t = t.replace("CN_rerun", "CN_qeeb").replace("CN_R_*", "CN_Q_*").replace("of 210", f"of {len(rows)}")
        t = t.replace("about 32 minutes", "about 5 minutes; if it freezes on the last QE runs, close SCAPS and run 2_COLLECT_QEEB.bat")
        with open(os.path.join(OUT, dst), "w", newline="", encoding="ascii") as fh:
            fh.write(t)
    print(len(rows), "runs")


if __name__ == "__main__":
    main()
