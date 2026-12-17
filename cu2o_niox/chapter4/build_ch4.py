# -*- coding: utf-8 -*-
"""Chapter 4 (results, discussion, conclusion) of the Cu2O/NiOx thesis, written into the Kashan template.
usage: python build_ch4.py <data_dir> <fig_dir> <template.docx> <out.docx>"""
import csv
import os
import sys

import docx
from docx.oxml import OxmlElement

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_helpers import Writer, _ppr, _run  # noqa: E402
from refs import REFS  # noqa: E402

DATA, FIG, TEMPLATE, OUT = sys.argv[1:5]
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def rd(name):
    out = []
    for r in csv.DictReader(open(os.path.join(DATA, name), encoding="utf-8")):
        o = {}
        for k, v in r.items():
            if k in ("struct", "structure", "NiOx_set", "status", "interface", "case", "study", "metal_side_layer"):
                o[k] = v; continue
            try:
                o[k] = float(v)
            except (TypeError, ValueError):
                o[k] = v
        out.append(o)
    return out


ok = lambda x: isinstance(x, float) and x == x
f = lambda x, nd=2: f"{x:.{nd}f}" if ok(x) else "—"
num = lambda i: str(i).translate(FA)

WF = rd("Tab03_WF_sweep_all.csv")
MECH = rd("Tab04_mechanism.csv")
WIN = rd("Tab02_WF_window.csv")
TOL = rd("Tab09_WF_tolerance_vs_doping.csv")
IFC = rd("Tab10_interfaces.csv")
DIAG = rd("Tab12_ideality_activation.csv")
ROB = rd("Tab13_robustness.csv")
BAR = rd("Tab15_barrier.csv")
VAL = rd("Tab01_validation.csv")
ST = rd("Tab00_run_status.csv")
TS = rd("Tab07_single_thickness.csv")
TM = rd("Tab05_thickness_maps.csv")
NAM = rd("Tab08_doping_maps.csv")
NITW = rd("Tab11_Nit_x_WF.csv")
OPT = rd("Tab16_optics.csv")
ABT = rd("Tab17_NiOx_setA.csv")
IFX = rd("Tab18_CuNi_interface.csv")
SENS = rd("Tab19_sensitivity.csv")
MCS = rd("Tab21_montecarlo_summary.csv")

LAB = {"CN": "Cu₂O/NiOₓ", "C": "Cu₂O", "N": "NiOₓ", "NC": "NiOₓ/Cu₂O", "0": "بدون HTL"}
SET = {"CN": "A", "C": "A", "N": "B", "NC": "B", "0": "A"}


def wf(s, w, k):
    r = [x for x in WF if x["struct"] == s and x["NiOx_set"] == SET[s] and abs(x["WF_eV"] - w) < 1e-6][0]
    return r[k]


def mech(s, w, k):
    return [x for x in MECH if x["struct"] == s and abs(x["WF_eV"] - w) < 1e-6][0][k]


def ifc(s, w, place, v, k):
    return [x for x in IFC if x["struct"] == s and abs(x["WF"] - w) < 1e-6 and x["interface"] == place
            and abs(x["Nit_or_Sn"] / v - 1) < 1e-6][0][k]


def sci(v):
    e = int(round(__import__("math").log10(v)))
    return f"10^{{{e}}}"


# ------------------------------------------------------------------ numbering (two passes)
NUM = {}
CITE = []


def C(*keys):
    out = []
    for k in keys:
        if k not in CITE:
            CITE.append(k)
        out.append(CITE.index(k) + 1)
    return "[" + "، ".join(str(n) for n in out) + "]"


class Dry:
    def __init__(self):
        self.f = self.t = self.e = 0

    def figure(self, path, caption, key=None, **k):
        self.f += 1; NUM["fig:" + key] = f"4-{self.f}"

    def table(self, caption, header, rows, key=None, **k):
        self.t += 1; NUM["tab:" + key] = f"4-{self.t}"

    def equation(self, text, key=None):
        self.e += 1; NUM["eq:" + key] = f"4-{self.e}"

    def __getattr__(self, name):
        return lambda *a, **k: None


class Real(Writer):
    def figure(self, path, caption, key=None, width_cm=16.0):
        return Writer.figure(self, path, caption, width_cm)

    def table(self, caption, header, rows, key=None, **k):
        return Writer.table(self, caption, header, rows, **k)

    def equation(self, text, key=None):
        return Writer.equation(self, text)

    def refs(self):
        for i, k in enumerate(CITE, 1):
            p = OxmlElement("w:p")
            p.append(_ppr(jc="left", line=276, after=80, bidi=False))
            p.append(_run(f"[{i}] ", rtl=False, size=11, font_cs="Times New Roman"))
            p.append(_run(REFS[k], rtl=False, size=11, font_cs="Times New Roman"))
            self._insert(p)


Fg = lambda k: NUM.get("fig:" + k, "?")
Tb = lambda k: NUM.get("tab:" + k, "?")
Eq = lambda k: NUM.get("eq:" + k, "?")
P = lambda name: os.path.join(FIG, name + ".png")

from chapter_text import build  # noqa: E402


def nobreak_hyphens(path):
    import re as _re, zipfile, shutil, tempfile
    tmp = tempfile.mktemp(suffix=".docx")
    shutil.copy(path, tmp)
    with zipfile.ZipFile(tmp) as zin, zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "word/document.xml":
                x = data.decode("utf-8")

                def fix(m):
                    open_tag, txt = m.group(1), m.group(2)
                    new = _re.sub(r"(?<![A-Za-z])(J|C|P|I|n|i|p)-(?=(V|f|i|p|n)(?![A-Za-z]))",
                                  lambda k: k.group(1) + "\u2011", txt)
                    return open_tag + new + "</w:t>"
                x = _re.sub(r'(<w:t(?: xml:space="preserve")?>)([^<]*)</w:t>', fix, x)
                data = x.encode("utf-8")
            zout.writestr(item, data)
    os.remove(tmp)


def main():
    G = dict(globals())
    build(Dry(), G)
    CITE.clear()
    doc = docx.Document(TEMPLATE)
    anchor = next(p for p in doc.paragraphs if p.text.strip() == "منابع و مراجع")
    w = Real(doc, anchor._p)
    build(w, G)
    doc.save(OUT)
    nobreak_hyphens(OUT)
    print("wrote", OUT, "| figures:", w.fig_n, "tables:", w.tab_n, "equations:", w.eq_n, "refs:", len(CITE))


if __name__ == "__main__":
    main()
