"""
Parse SCAPS outputs of CN_study.script (CN_results*.zip unpacked into one folder) into checked CSV tables.

usage: python parse_results.py <folder_with_CN_files> <out_folder> [run_manifest.csv]

Checks every run (LESSONS / references/scaps.md):
  missing            no output file
  failed             no J-V data in the last block, or the block belongs to another .def (stale copy),
                     or it is byte-identical to the previous run's block (SCAPS re-saved an old result)
  stopped_before_Voc J-V stopped before Voc: only Jsc kept
  artefact_Voc       Voc extrapolated or > Eg(FAPbI3)/q = 1.51 V: Voc, FF dropped, PCE kept only if not extrapolated
  ok
"""
import csv
import glob
import os
import re
import sys

EG_ABS = 1.51


def read(p):
    with open(p, encoding="latin-1") as fh:
        return fh.read().replace("\r\n", "\n").replace("\r", "\n")


def last_block(t):
    k = t.rfind("Single shot simulation #")
    if k < 0:
        k = t.rfind("SCAPS 3.3")
    return t[k:] if k >= 0 else t


def num_rows(block, ncol_min=2):
    rows = []
    for line in block.split("\n"):
        parts = line.split()
        if len(parts) >= ncol_min and re.match(r"^-?\d", parts[0]):
            try:
                rows.append([float(x) for x in parts])
            except ValueError:
                pass
    return rows


def deffile(block):
    m = re.search(r"problem definition file :\s*(.+)", block)
    return re.split(r"[\\/]", m.group(1).strip())[-1] if m else ""


def param(block, key):
    m = re.search(rf"^{key} =\s*([-\d.eE+]+)\s*\S*\s*(extrapolated)?", block, re.M)
    return (float(m.group(1)), bool(m.group(2))) if m else (None, False)


IVCOLS = ["V", "J", "Jrec", "Jgen", "Jbulk", "Jifr", "Jminor_left", "Jminor_right", "J_SRH", "J_rad", "J_auger"]


def parse_iv(block):
    rows = [r for r in num_rows(block, 11) if len(r) == 11]
    res = {k: param(block, k) for k in ("Voc", "Jsc", "FF", "eta", "V_MPP", "J_MPP")}
    return rows, res


def interp(rows, V, col):
    for a, b in zip(rows, rows[1:]):
        if min(a[0], b[0]) <= V <= max(a[0], b[0]):
            f = 0 if b[0] == a[0] else (V - a[0]) / (b[0] - a[0])
            return a[col] + f * (b[col] - a[col])
    return None


def main(src, dst, manifest):
    os.makedirs(dst, exist_ok=True)
    files = {os.path.basename(p): p for p in glob.glob(os.path.join(src, "**", "CN_*.*"), recursive=True)}
    runs = list(csv.DictReader(open(manifest, encoding="utf-8")))
    status, summary, prev_block = [], [], None
    curves = os.path.join(dst, "curves")
    os.makedirs(curves, exist_ok=True)
    for r in runs:
        fn, kind = r["file"], r["kind"]
        st, note, out = "ok", "", dict(r)
        if fn not in files:
            st = "missing"
            block = None
        else:
            block = last_block(read(files[fn]))
            d = deffile(block)
            if d and d.lower() != r["def_file"].lower():
                st, note = "failed", f"stale: block is from {d}"
            elif prev_block is not None and block == prev_block:
                st, note = "failed", "stale: identical to previous run"
        if block is not None and st == "ok":
            if kind == "iv":
                rows, res = parse_iv(block)
                voc, vx = res["Voc"]
                jsc = res["Jsc"][0]
                if not rows:
                    st, note = "failed", "no J-V rows"
                elif voc is None:
                    st, note = ("stopped_before_Voc", "only Jsc kept") if jsc is not None else ("failed", "no Voc/Jsc")
                    out.update(Jsc=jsc)
                else:
                    out.update(Voc=voc, Jsc=jsc, FF=res["FF"][0], PCE=res["eta"][0],
                               V_MPP=res["V_MPP"][0], J_MPP=res["J_MPP"][0])
                    if vx or voc > EG_ABS:
                        st, note = "artefact_Voc", "Voc extrapolated or > Eg/q"
                        out.update(Voc=None, FF=None)
                        if res["eta"][1]:
                            out.update(PCE=None)
                    vm = res["V_MPP"][0]
                    for tag, V in (("MPP", vm), ("Voc", voc)):
                        if V is None:
                            continue
                        for c in ("Jbulk", "Jifr", "Jminor_left", "Jminor_right"):
                            v = interp(rows, V, IVCOLS.index(c))
                            out[f"{c}_at_{tag}"] = v
                with open(os.path.join(curves, fn + ".csv"), "w", newline="") as fh:
                    w = csv.writer(fh)
                    w.writerow(IVCOLS)
                    w.writerows(rows)
            elif kind in ("qe", "cv", "eb"):
                rows = num_rows(block, 2)
                if not rows:
                    st, note = "failed", "no numeric rows"
                with open(os.path.join(curves, fn + ".csv"), "w", newline="") as fh:
                    csv.writer(fh).writerows(rows)
        prev_block = block if block is not None else prev_block
        out.update(status=st, note=note)
        status.append(dict(run=r["run"], file=fn, study=r["study"], status=st, note=note))
        if kind == "iv":
            summary.append(out)
    with open(os.path.join(dst, "run_status.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(status[0]))
        w.writeheader()
        w.writerows(status)
    keys = []
    for s in summary:
        keys += [k for k in s if k not in keys]
    with open(os.path.join(dst, "summary_iv.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(summary)
    from collections import Counter
    print("status:", dict(Counter(s["status"] for s in status)))
    print("per study:", {k: dict(v) for k, v in
                         {st: Counter(s["status"] for s in status if s["study"] == st)
                          for st in sorted({s["study"] for s in status})}.items()})


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else os.path.join(here, "package", "run_manifest.csv"))
