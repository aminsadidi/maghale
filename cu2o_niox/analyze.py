"""
Figures and tables for the Cu2O/NiOx thesis from checked SCAPS outputs.

usage: python analyze.py <parsed_dir> <out_dir> [<parsed_rerun_dir> ...]  (applied in order)
  parsed_dir: output of parse_results.py (summary_iv.csv, run_status.csv, curves/)
  parsed_rerun_dir: optional, parse_results.py output for the rerun manifest; a rerun result replaces a run
                    that failed in the first pass (never an ok one). Every figure note says which runs are missing.
Only SCAPS results are plotted. Failed / non-converged points are left out (gaps), never interpolated.
"""
import csv
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt          # noqa: E402
import numpy as np                       # noqa: E402

EG = 1.51
VT = 0.025852
# display structures: (struct, NiOx set, label). NiOx set B (same VBM, Eg 3.49) where NiOx touches FAPbI3
DISP = [("CN", "A", "Cu$_2$O/NiO$_x$"), ("C", "A", "Cu$_2$O"), ("N", "B", "NiO$_x$ (set B)"),
        ("NC", "B", "NiO$_x$/Cu$_2$O (set B)"), ("0", "A", "HTL-free")]
COL = {"CN": "#257de0", "C": "#f47230", "N": "#00b894", "NC": "#f2a600", "0": "#6a4ce2"}
MRK = {"CN": "o", "C": "s", "N": "^", "NC": "D", "0": "v"}
VBM = {"Cu2O": 3.2 + 2.17, "NiOx": 1.46 + 3.8}          # eV below vacuum (both NiOx sets: 5.26)
METAL_SIDE = {"C": "Cu2O", "N": "NiOx", "CN": "NiOx", "NC": "Cu2O"}
NUM = ["wf", "Voc", "Jsc", "FF", "PCE", "V_MPP", "J_MPP", "dC", "dN", "NA_C", "NA_N", "NA_metal_side", "Nit", "Sn",
       "light", "T", "Nt_abs", "chi_NiOx", "Jbulk_at_MPP", "Jifr_at_MPP", "Jminor_left_at_MPP", "Jminor_right_at_MPP",
       "Jbulk_at_Voc", "Jifr_at_Voc", "Jminor_left_at_Voc"]

plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "lines.linewidth": 2, "lines.markersize": 6,
                     "legend.frameon": False, "savefig.dpi": 300, "savefig.bbox": "tight"})


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def load(parsed, reruns=()):
    rows = list(csv.DictReader(open(os.path.join(parsed, "summary_iv.csv"), encoding="utf-8")))
    for r in rows:
        r["_curves"] = os.path.join(parsed, "curves")
    for rerun in reruns:
        rr = {r["tag"]: r for r in csv.DictReader(open(os.path.join(rerun, "summary_iv.csv"), encoding="utf-8"))}
        for i, r in enumerate(rows):
            n = rr.get(r["tag"])
            if r["status"] != "ok" and n is not None and (n["status"] == "ok" or
                                                          (n["status"] != "failed" and r["status"] == "failed")):
                n = dict(n, file=n["file"], rerun="yes")
                n["_curves"] = os.path.join(rerun, "curves")
                rows[i] = n
    for r in rows:
        for k in NUM:
            if k in r:
                r[k] = f(r[k])
    return rows


class Data:
    def __init__(self, rows):
        self.rows = rows

    def sel(self, study, struct=None, nset=None, **kw):
        out = []
        for r in self.rows:
            if r["study"] != study or (struct and r["struct"] != struct) or (nset and r["nset"] != nset):
                continue
            if all((r.get(k) == v) if not isinstance(v, float) else (r.get(k) is not None and abs(r[k] - v) < 1e-9 * max(1, abs(v)))
                   for k, v in kw.items()):
                out.append(r)
        return out


def ok(r, key="PCE"):
    return r is not None and r["status"] in ("ok", "artefact_Voc") and r.get(key) is not None


def series(rows, xkey, ykey):
    pts = sorted((r[xkey], r[ykey]) for r in rows if ok(r, ykey) and r.get(xkey) is not None)
    return [p[0] for p in pts], [p[1] for p in pts]


def save(fig, out, name):
    fig.savefig(os.path.join(out, name + ".png"))
    plt.close(fig)


def wcsv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


def wf_window(xs, ys, frac=0.95):
    """lowest WF from which PCE stays >= frac*max (linear interpolation between converged neighbours)"""
    if not xs:
        return None
    pmax = max(ys)
    th = frac * pmax
    best = None
    for i in range(len(xs) - 1, -1, -1):
        if ys[i] >= th:
            best = xs[i]
            if i > 0 and ys[i - 1] < th and xs[i] - xs[i - 1] <= 0.11:
                best = xs[i - 1] + (th - ys[i - 1]) / (ys[i] - ys[i - 1]) * (xs[i] - xs[i - 1])
                break
        else:
            break
    return best


def read_curve(r):
    p = os.path.join(r["_curves"], r["file"] + ".csv")
    if not os.path.exists(p):
        return None
    with open(p) as fh:
        rd = csv.reader(fh)
        head = next(rd)
        a = np.array([[float(x) for x in row] for row in rd if row])
    return head, a


# ------------------------------------------------------------------------------------------------ figures
def fig_validation(D, out, T):
    r = D.sel("V")[0]
    c = read_curve(r)
    fig, ax = plt.subplots(figsize=(4.2, 3.2))
    if c:
        a = c[1]
        ax.plot(a[:, 0], -a[:, 1], color=COL["CN"], label="SCAPS (this work)")
    ax.set_xlabel("Voltage (V)")
    ax.set_ylabel("J (mA cm$^{-2}$)")
    ax.set_ylim(0, 28)
    ax.set_xlim(0, 1.0)
    ax.set_title("Validation: Stanić et al. 2022 cell", fontsize=10)
    save(fig, out, "Fig01_validation_JV")
    rows = [["Experiment (S1 Table 2 p.5)", 0.93, 20.44, 57.62, 11.00],
            ["SCAPS fit of S1 (S1 Table 2 p.5)", 0.94, 20.80, 54.29, 10.72],
            ["This work", r["Voc"], r["Jsc"], r["FF"], r["PCE"]]]
    wcsv(os.path.join(out, "Tab01_validation.csv"), ["case", "Voc_V", "Jsc_mAcm2", "FF_pct", "PCE_pct"], rows)
    T["Tab01_validation"] = (["case", "Voc_V", "Jsc_mAcm2", "FF_pct", "PCE_pct"], rows)


def fig_wf(D, out, T):
    fig, axs = plt.subplots(2, 2, figsize=(8, 6), sharex=True)
    keys = [("PCE", "PCE (%)"), ("Voc", "V$_{oc}$ (V)"), ("FF", "FF (%)"), ("Jsc", "J$_{sc}$ (mA cm$^{-2}$)")]
    table, win = [], []
    for s, n, lab in DISP:
        rows = D.sel("WF", s, n)
        for ax, (k, yl) in zip(axs.flat, keys):
            x, y = series(rows, "wf", k)
            ax.plot(x, y, marker=MRK[s], color=COL[s], label=lab, mfc="white" if s in ("N", "NC") else COL[s])
            ax.set_ylabel(yl)
        x, y = series(rows, "wf", "PCE")
        w95, w90 = wf_window(x, y, 0.95), wf_window(x, y, 0.90)
        p45 = [r for r in rows if r["wf"] == 4.5 and ok(r)]
        win.append([lab.replace("$_2$", "2").replace("$_x$", "x"), max(y) if y else None, w95, w90,
                    p45[0]["PCE"] if p45 else None, sum(1 for r in rows if not ok(r)), len(rows)])
        for r in rows:
            table.append([s, n, r["wf"], r["status"], r["Voc"], r["Jsc"], r["FF"], r["PCE"]])
    for ax in axs[1]:
        ax.set_xlabel("Back-contact work function (eV)")
    axs[0, 0].legend(fontsize=8, loc="lower right")
    fig.tight_layout()
    save(fig, out, "Fig02_WF_sweep_all_structures")
    h = ["structure", "PCEmax_pct", "WF_95pct_eV", "WF_90pct_eV", "PCE_at_4.5eV", "nonconverged_points", "points"]
    wcsv(os.path.join(out, "Tab02_WF_window.csv"), h, win)
    T["Tab02_WF_window"] = (h, win)
    h2 = ["struct", "NiOx_set", "WF_eV", "status", "Voc_V", "Jsc", "FF", "PCE"]
    wcsv(os.path.join(out, "Tab03_WF_sweep_all.csv"), h2, table)
    T["Tab03_WF_sweep_all"] = (h2, table)
    # set A vs set B check where both converge
    diffs = []
    for s in ("CN",):
        a = {r["wf"]: r["PCE"] for r in D.sel("WF", s, "A") if ok(r)}
        b = {r["wf"]: r["PCE"] for r in D.sel("WF", s, "B") if ok(r)}
        diffs += [abs(a[w] - b[w]) for w in a if w in b]
    return max(diffs) if diffs else None


def fig_jv(D, out):
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.2), sharey=True)
    for ax, wf in zip(axs, (4.5, 5.1)):
        for s, n, lab in DISP:
            rs = [r for r in D.sel("WF", s, n) if r["wf"] == wf and r["status"] in ("ok", "artefact_Voc")]
            if not rs:
                continue
            c = read_curve(rs[0])
            if c:
                a = c[1]
                ax.plot(a[:, 0], -a[:, 1], color=COL[s], label=lab)
        ax.set_title(f"WF = {wf} eV", fontsize=10)
        ax.set_xlabel("Voltage (V)")
        ax.set_xlim(0, 1.25)
        ax.set_ylim(0, 28)
    axs[0].set_ylabel("J (mA cm$^{-2}$)")
    axs[0].legend(fontsize=8, loc="lower left")
    fig.tight_layout()
    save(fig, out, "Fig03_JV_low_vs_high_WF")


def fig_mechanism(D, out, T):
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.3))
    rows_t = []
    for s, n, lab in DISP[:4]:
        rows = D.sel("WF", s, n)
        x, y = series(rows, "wf", "Jminor_left_at_MPP")
        axs[0].semilogy(x, [max(v, 1e-12) for v in y], marker=MRK[s], color=COL[s], label=lab)
        x2, y2 = series(rows, "wf", "FF")
        phi = [VBM[METAL_SIDE[s]] - w for w in x2]
        axs[1].plot(phi, y2, marker=MRK[s], color=COL[s], ls="none", label=lab)
        for r in rows:
            rows_t.append([s, n, r["wf"], VBM[METAL_SIDE[s]] - r["wf"], r["FF"], r.get("Jminor_left_at_MPP"),
                           r.get("Jifr_at_MPP"), r.get("Jbulk_at_MPP")])
    axs[0].set_xlabel("Back-contact work function (eV)")
    axs[0].set_ylabel("Electron loss to back metal at MPP\n(J$_{minor,left}$, mA cm$^{-2}$)")
    axs[1].set_xlabel("Hole barrier φ$_b$ = E$_V$(metal-side HTL) − WF (eV)")
    axs[1].set_ylabel("FF (%)")
    axs[1].axvline(0, color="#999999", lw=0.8)
    axs[0].legend(fontsize=8)
    fig.tight_layout()
    save(fig, out, "Fig04_mechanism_leakage_and_barrier")
    h = ["struct", "NiOx_set", "WF_eV", "phi_b_eV", "FF", "Jminor_left_MPP", "Jifr_MPP", "Jbulk_MPP"]
    wcsv(os.path.join(out, "Tab04_mechanism.csv"), h, rows_t)
    T["Tab04_mechanism"] = (h, rows_t)


def heat(ax, rows, xk, yk, xs, ys, title, vmin, vmax):
    M = np.full((len(ys), len(xs)), np.nan)
    for r in rows:
        if ok(r) and r[xk] in xs and r[yk] in ys:
            M[ys.index(r[yk]), xs.index(r[xk])] = r["PCE"]
    if np.isfinite(M).any():
        lo, hi = np.nanmin(M), np.nanmax(M)
        vmin, vmax = lo - 0.15 * max(hi - lo, 0.5), hi
    im = ax.imshow(M, origin="lower", cmap="Blues", vmin=vmin, vmax=vmax, aspect="auto")
    ax.figure.colorbar(im, ax=ax, shrink=0.85, label="PCE (%)", pad=0.02)
    ax.set_xticks(range(len(xs)))
    ax.set_yticks(range(len(ys)))
    for i in range(len(ys)):
        for j in range(len(xs)):
            v = M[i, j]
            ax.text(j, i, "×" if np.isnan(v) else f"{v:.1f}", ha="center", va="center", fontsize=6.5,
                    color="#191919" if np.isnan(v) or v < (vmin + vmax) / 2 else "white")
    ax.set_title(title.replace(": PCE (%)", ""), fontsize=10)
    ax.grid(False)
    return im, M


def fig_thickness(D, out, T):
    DS = [10, 20, 30, 50, 75, 100, 150, 200]
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.8))
    tabs = []
    for ax, wf in zip(axs, (4.5, 5.1)):
        rows = [r for r in D.sel("T", "CN", "A") if r["wf"] == wf]
        im, M = heat(ax, rows, "dN", "dC", [float(d) for d in DS], [float(d) for d in DS],
                     f"Cu$_2$O/NiO$_x$, WF {wf} eV: PCE (%)", 14, 26)
        ax.set_xticklabels(DS)
        ax.set_yticklabels(DS)
        ax.set_xlabel("NiO$_x$ thickness (nm)")
        ax.set_ylabel("Cu$_2$O thickness (nm)")
        for r in rows:
            tabs.append(["CN", "A", wf, r["dC"], r["dN"], r["status"], r["Voc"], r["FF"], r["PCE"]])
    axs[1].set_ylabel("")
    fig.tight_layout()
    save(fig, out, "Fig05_thickness_map_CN")
    for r in D.sel("T", "NC", "B"):
        tabs.append(["NC", "B", r["wf"], r["dC"], r["dN"], r["status"], r["Voc"], r["FF"], r["PCE"]])
    h = ["struct", "NiOx_set", "WF", "dCu2O_nm", "dNiOx_nm", "status", "Voc", "FF", "PCE"]
    wcsv(os.path.join(out, "Tab05_thickness_maps.csv"), h, tabs)
    T["Tab05_thickness_maps"] = (h, tabs)
    # ratio at fixed 100 nm
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.2), sharey=True)
    cmap = plt.get_cmap("Blues")
    tr = []
    for ax, (s, n, lab) in zip(axs, [("CN", "A", "Cu$_2$O/NiO$_x$"), ("NC", "B", "NiO$_x$/Cu$_2$O (set B)")]):
        for i, wf in enumerate([4.2, 4.4, 4.6, 4.8, 5.0, 5.2]):
            rows = [r for r in D.sel("TR", s, n) if r["wf"] == wf]
            x, y = series(rows, "dC", "PCE")
            ax.plot(x, y, marker="o", color=cmap(0.35 + 0.11 * i), label=f"{wf} eV")
            for r in rows:
                tr.append([s, n, wf, r["dC"], r["dN"], r["status"], r["Voc"], r["FF"], r["PCE"]])
        ax.set_title(lab, fontsize=10)
        ax.set_xlabel("Cu$_2$O share of 100 nm HTL (nm)")
    axs[0].set_ylabel("PCE (%)")
    axs[1].legend(fontsize=7, title="WF", title_fontsize=7, loc="upper left", bbox_to_anchor=(1.01, 1), frameon=False)
    fig.tight_layout()
    save(fig, out, "Fig06_thickness_ratio")
    wcsv(os.path.join(out, "Tab06_thickness_ratio.csv"), h, tr)
    T["Tab06_thickness_ratio"] = (h, tr)
    # single layers
    fig, ax = plt.subplots(figsize=(4.5, 3.2))
    ts = []
    for s, n, lab, key in [("C", "A", "Cu$_2$O", "dC"), ("N", "B", "NiO$_x$ (set B)", "dN")]:
        for wf, ls in ((4.5, "--"), (5.1, "-")):
            rows = [r for r in D.sel("TS", s, n) if r["wf"] == wf]
            x, y = series(rows, key, "PCE")
            ax.plot(x, y, ls=ls, marker=MRK[s], color=COL[s], label=f"{lab}, {wf} eV")
            for r in rows:
                ts.append([s, n, wf, r[key], r["status"], r["Voc"], r["FF"], r["PCE"]])
    ax.set_xlabel("Single HTL thickness (nm)")
    ax.set_ylabel("PCE (%)")
    ax.legend(fontsize=7)
    save(fig, out, "Fig07_single_layer_thickness")
    h2 = ["struct", "NiOx_set", "WF", "d_nm", "status", "Voc", "FF", "PCE"]
    wcsv(os.path.join(out, "Tab07_single_thickness.csv"), h2, ts)
    T["Tab07_single_thickness"] = (h2, ts)


def fig_doping(D, out, T):
    NA = [1e14, 1e15, 1e16, 1e17, 1e18, 1e19, 1e20]
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.8))
    tab = []
    for ax, wf in zip(axs, (4.5, 5.1)):
        rows = [r for r in D.sel("NA", "CN", "A") if r["wf"] == wf]
        im, M = heat(ax, rows, "NA_N", "NA_C", NA, NA, f"Cu$_2$O/NiO$_x$, WF {wf} eV: PCE (%)", 14, 26)
        lab = [f"1e{int(math.log10(v))}" for v in NA]
        ax.set_xticklabels(lab, rotation=45)
        ax.set_yticklabels(lab)
        ax.set_xlabel("N$_A$ NiO$_x$ (cm$^{-3}$)")
        ax.set_ylabel("N$_A$ Cu$_2$O (cm$^{-3}$)")
        for r in rows:
            tab.append(["CN", "A", wf, r["NA_C"], r["NA_N"], r["status"], r["Voc"], r["FF"], r["PCE"]])
    axs[1].set_ylabel("")
    fig.tight_layout()
    save(fig, out, "Fig08_doping_map_CN")
    for r in D.sel("NA", "NC", "B"):
        tab.append(["NC", "B", r["wf"], r["NA_C"], r["NA_N"], r["status"], r["Voc"], r["FF"], r["PCE"]])
    h = ["struct", "NiOx_set", "WF", "NA_Cu2O", "NA_NiOx", "status", "Voc", "FF", "PCE"]
    wcsv(os.path.join(out, "Tab08_doping_maps.csv"), h, tab)
    T["Tab08_doping_maps"] = (h, tab)
    # doping x WF tolerance
    fig, axs = plt.subplots(2, 2, figsize=(8, 6), sharex=True, sharey=True)
    cmap = plt.get_cmap("Blues")
    tol = []
    for ax, (s, n, lab) in zip(axs.flat, DISP[:4]):
        for i, a in enumerate([1e16, 1e17, 1e18, 1e19, 1e20]):
            rows = D.sel("WF", s, n) if a == 1e18 else D.sel("NW", s, n, NA_metal_side=a)
            x, y = series(rows, "wf", "PCE")
            ax.plot(x, y, marker="o", ms=3.5, color=cmap(0.3 + 0.15 * i), label=f"1e{int(math.log10(a))}")
            tol.append([lab.replace("$_2$", "2").replace("$_x$", "x"), METAL_SIDE[s], a, wf_window(x, y, 0.95),
                        wf_window(x, y, 0.90), max(y) if y else None, sum(1 for r in rows if not ok(r))])
        ax.set_title(f"{lab}: N$_A$ of {METAL_SIDE[s].replace('2', '$_2$').replace('x', '$_x$')} (metal side)",
                     fontsize=9)
    for ax in axs[1]:
        ax.set_xlabel("Back-contact work function (eV)")
    for ax in axs[:, 0]:
        ax.set_ylabel("PCE (%)")
    axs[0, 0].legend(fontsize=7, title="N$_A$ (cm$^{-3}$)", title_fontsize=7)
    fig.tight_layout()
    save(fig, out, "Fig09_doping_x_WF_tolerance")
    h2 = ["structure", "metal_side_layer", "NA_cm3", "WF_95pct_eV", "WF_90pct_eV", "PCEmax", "nonconverged"]
    wcsv(os.path.join(out, "Tab09_WF_tolerance_vs_doping.csv"), h2, tol)
    T["Tab09_WF_tolerance_vs_doping"] = (h2, tol)


def fig_interfaces(D, out, T):
    fig, axs = plt.subplots(2, 3, figsize=(11, 6))
    tab = []
    base = {}
    for s, n, lab in DISP[:4]:
        for wf in (4.5, 5.1):
            b = [r for r in D.sel("WF", s, n) if r["wf"] == wf]
            base[(s, wf)] = b[0] if b else None
    for row, wf in enumerate((4.5, 5.1)):
        for col, place in enumerate(("abs_htl", "htl_htl", "back_Sn")):
            ax = axs[row, col]
            for s, n, lab in DISP[:4]:
                if place == "htl_htl" and s in ("C", "N"):
                    continue
                rows = [r for r in D.sel("IF", s, n, interface=place) if r["wf"] == wf]
                b = base[(s, wf)]
                if b is not None:
                    b = dict(b, Nit=1e10, Sn=1e7)
                    rows = rows + [b]
                key = "Sn" if place == "back_Sn" else "Nit"
                x, y = series(rows, key, "PCE")
                ax.semilogx(x, y, marker=MRK[s], color=COL[s], label=lab)
                for r in rows:
                    tab.append([s, n, wf, place, r.get(key), r["status"], r["Voc"], r["FF"], r["PCE"]])
            name = {"abs_htl": "FAPbI$_3$/HTL$_1$ N$_{it}$ (cm$^{-2}$)", "htl_htl": "Cu$_2$O/NiO$_x$ N$_{it}$ (cm$^{-2}$)",
                    "back_Sn": "back-contact S$_n$ (cm s$^{-1}$)"}[place]
            ax.set_xlabel(name)
            ax.set_title(f"WF {wf} eV", fontsize=9)
            if col == 0:
                ax.set_ylabel("PCE (%)")
    axs[0, 0].legend(fontsize=7)
    fig.tight_layout()
    save(fig, out, "Fig10_interface_defects")
    # front interface reference and Nit x WF
    for r in D.sel("IFE"):
        tab.append(["CN", "A", r["wf"], "etl_abs", r["Nit"], r["status"], r["Voc"], r["FF"], r["PCE"]])
    h = ["struct", "NiOx_set", "WF", "interface", "Nit_or_Sn", "status", "Voc", "FF", "PCE"]
    wcsv(os.path.join(out, "Tab10_interfaces.csv"), h, tab)
    T["Tab10_interfaces"] = (h, tab)
    fig, ax = plt.subplots(figsize=(4.5, 3.2))
    cmap = plt.get_cmap("Blues")
    ifw = []
    for i, v in enumerate((1e10, 1e12, 1e14)):
        rows = D.sel("WF", "CN", "A") if v == 1e10 else D.sel("IFW", "CN", "A", Nit=v)
        x, y = series(rows, "wf", "PCE")
        ax.plot(x, y, marker="o", ms=3.5, color=cmap(0.45 + 0.25 * i), label=f"1e{int(math.log10(v))} cm$^{{-2}}$")
        ifw.append(["CN", v, wf_window(x, y, 0.95), max(y) if y else None])
    ax.set_xlabel("Back-contact work function (eV)")
    ax.set_ylabel("PCE (%)")
    ax.set_title("Cu$_2$O/NiO$_x$: FAPbI$_3$/Cu$_2$O N$_{it}$", fontsize=9)
    ax.legend(fontsize=7)
    save(fig, out, "Fig11_Nit_x_WF")
    h2 = ["struct", "Nit_abs_htl", "WF_95pct", "PCEmax"]
    wcsv(os.path.join(out, "Tab11_Nit_x_WF.csv"), h2, ifw)
    T["Tab11_Nit_x_WF"] = (h2, ifw)


def fig_diagnostics(D, out, T):
    fig, axs = plt.subplots(1, 2, figsize=(8, 4.2))
    tab = []
    for s, n, lab in DISP:
        for wf, ls in ((4.5, "--"), (5.1, "-")):
            rows = [r for r in D.sel("LI", s, n) if r["wf"] == wf]
            x, y = series(rows, "light", "Voc")
            if len(x) >= 3:
                lx = np.log(x)
                k = np.polyfit(lx, y, 1)[0]
                nid = k / VT
                if nid < 1:  # barrier-limited: slope is not a recombination ideality factor
                    nid = None
                nl = f"n={nid:.2f}" if nid else "n: barrier-limited"
                axs[0].plot(lx, y, ls=ls, marker=MRK[s], color=COL[s], label=f"{lab}, {wf} eV ({nl})")
            else:
                nid = None
            rt = [r for r in D.sel("TT", s, n) if r["wf"] == wf]
            xt, yt = series(rt, "T", "Voc")
            Ea = None
            if len(xt) >= 3:
                p = np.polyfit(xt, yt, 1)
                Ea = p[1]
                axs[1].plot(xt, yt, ls=ls, marker=MRK[s], color=COL[s])
            tab.append([lab.replace("$_2$", "2").replace("$_x$", "x"), wf, nid, len(x), Ea, len(xt)])
    axs[0].set_xlabel("ln(light intensity / 1 sun)")
    axs[0].set_ylabel("V$_{oc}$ (V)")
    fig.legend(*axs[0].get_legend_handles_labels(), loc="lower center", ncol=3, fontsize=6.5, frameon=False)
    axs[1].set_xlabel("Temperature (K)")
    axs[1].set_ylabel("V$_{oc}$ (V)")
    fig.tight_layout(rect=(0, 0.13, 1, 1))
    save(fig, out, "Fig12_ideality_and_temperature")
    h = ["structure", "WF", "ideality_n", "points_n", "Ea_eV_(Voc at 0 K)", "points_T"]
    wcsv(os.path.join(out, "Tab12_ideality_activation.csv"), h, tab)
    T["Tab12_ideality_activation"] = (h, tab)


def fig_cv(rerun, out, T):
    """dark C-V at 1 kHz (Mott-Schottky); C-V runs only exist in the rerun (first pass never reached them)"""
    if not rerun:
        return
    st = {r["file"]: r["status"] for r in csv.DictReader(open(os.path.join(rerun, "run_status.csv"), encoding="utf-8"))}
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.4), sharey=True)
    tab = []
    for ax, wf in zip(axs, ("450", "510")):
        for s, n, lab in DISP:
            tag = s if s in ("0", "C") else s + n
            name = f"CN_R_CV_{tag}_WF{wf}.cv"
            p = os.path.join(rerun, "curves", name + ".csv")
            if st.get(name) != "ok" or not os.path.exists(p):
                continue
            a = np.array([[float(x) for x in row] for row in csv.reader(open(p)) if row])
            m = a[:, 1] > 0                       # negative capacitance (HTL-free, forward bias) has no 1/C^2
            V, C = a[m, 0], a[m, 1] * 1e-9        # F/cm2
            ax.plot(V, 1 / C ** 2 / 1e15, marker=MRK[s], ms=3.5, color=COL[s], label=lab)
            for v, c, w, na in a[:, :5][:, [0, 1, 3, 4]]:
                tab.append([lab.replace("$_2$", "2").replace("$_x$", "x"), int(wf) / 100, v, c, w, na])
        ax.set_title(f"WF {int(wf) / 100:.1f} eV, dark, 1 kHz", fontsize=9)
        ax.set_xlabel("Voltage (V)")
    axs[0].set_ylabel("1/C$^2$ (10$^{15}$ cm$^4$ F$^{-2}$)")
    axs[1].legend(fontsize=7, loc="upper left", bbox_to_anchor=(1.01, 1))
    fig.tight_layout()
    save(fig, out, "Fig13_Mott_Schottky")
    h = ["structure", "WF_eV", "V", "C_nF_cm2", "W_um", "Napp_cm3"]
    wcsv(os.path.join(out, "Tab14_CV.csv"), h, tab)
    T["Tab14_CV"] = (h, tab)


def fig_bands(reruns, out, T):
    """dark equilibrium band diagrams near the back contact (objective 3: barrier height and width)"""
    found = {}
    for d in reruns:
        for name in os.listdir(os.path.join(d, "curves")):
            if name.startswith("CN_X_B_EB_") and name.endswith(".eb.csv"):
                found[name[len("CN_X_B_EB_"):-len(".eb.csv")]] = os.path.join(d, "curves", name)
    if not found:
        return
    first = {"CNA": 0.05, "C": 0.1, "NB": 0.1, "NCB": 0.05, "0": 0.55}      # metal-side layer thickness, um
    show = [("CNA", "CN"), ("C", "C"), ("NB", "N"), ("NCB", "NC"), ("0", "0")]
    lab = {s: l for s, n, l in DISP}
    fig, axs = plt.subplots(2, 5, figsize=(13, 5.2), sharey=True, sharex=True)
    tab = []
    for i, wf in enumerate(("450", "510")):
        for j, (tag, s) in enumerate(show):
            ax = axs[i, j]
            p = found.get(f"{tag}_WF{wf}")
            if not p:
                ax.text(0.5, 0.5, "no data", transform=ax.transAxes, ha="center")
                continue
            rr = [row for row in csv.reader(open(p)) if row]
            a = np.array([[float(x) for x in row] for row in rr if len(row) == len(rr[0])])
            x, Ec, Ev, E = a[:, 1], a[:, 3], a[:, 6], a[:, 12]
            m = x <= 0.45
            ax.plot(x[m] * 1000, Ec[m], color=COL[s], lw=1.6, label="E$_C$")
            ax.plot(x[m] * 1000, Ev[m], color=COL[s], lw=1.6, ls="--", label="E$_V$")
            ax.axhline(0, color="#7a7a7a", lw=0.9, ls=":")
            phib = -Ev[0]
            k = (x <= first[tag])
            Ek = np.abs(E[k])
            w = x[k][np.argmax(Ek < 0.1 * Ek[0])] if E[0] > 0 and (Ek < 0.1 * Ek[0]).any() else None
            if w is not None:
                ax.axvspan(0, w * 1000, color="#d9d9d9", alpha=0.5, lw=0)
            ax.set_title(f"{lab[s]}, WF {int(wf) / 100:.1f} eV", fontsize=8)
            ax.text(0.97, 0.95, f"$\\varphi_b$ = {phib:.2f} eV\nw = " + (f"{w * 1000:.0f} nm" if w is not None else "n/a"), transform=ax.transAxes,
                    ha="right", va="top", fontsize=7)
            tab.append([lab[s].replace("$_2$", "2").replace("$_x$", "x"), int(wf) / 100, round(phib, 3), round(w * 1000, 1) if w is not None else None,
                        float(E[0]), first[tag] * 1000])
    for ax in axs[1]:
        ax.set_xlabel("Distance from back metal (nm)")
    for ax in axs[:, 0]:
        ax.set_ylabel("Energy vs E$_F$ (eV)")
    axs[0, 0].legend(fontsize=7, loc="center right")
    fig.tight_layout()
    save(fig, out, "Fig14_band_diagrams_back_contact")
    h = ["structure", "WF_eV", "hole_barrier_phi_b_eV (E_F - E_V at metal)", "barrier_width_nm (|E| < 10% of contact value)",
         "E_field_at_contact_V_cm", "metal_side_layer_nm"]
    wcsv(os.path.join(out, "Tab15_barrier.csv"), h, tab)
    T["Tab15_barrier"] = (h, tab)


def tables_robustness(D, out, T):
    rows = []
    for st in ("NT", "CHI", "SEN"):
        for r in D.sel(st):
            rows.append([st, r["struct"], r["nset"], r["wf"], r.get("Nt_abs"), r.get("chi_NiOx"), r.get("case"),
                         r["status"], r["Voc"], r["FF"], r["PCE"]])
    h = ["study", "struct", "NiOx_set", "WF", "Nt_abs", "chi_NiOx", "case", "status", "Voc", "FF", "PCE"]
    wcsv(os.path.join(out, "Tab13_robustness.csv"), h, rows)
    T["Tab13_robustness"] = (h, rows)


def status_table(D, out, T):
    from collections import Counter, defaultdict
    c = defaultdict(Counter)
    for r in D.rows:
        c[r["study"]][r["status"]] += 1
    sts = ["ok", "artefact_Voc", "stopped_before_Voc", "failed", "missing"]
    rows = [[k] + [c[k][s] for s in sts] + [sum(c[k].values())] for k in sorted(c)]
    h = ["study"] + sts + ["total"]
    wcsv(os.path.join(out, "Tab00_run_status.csv"), h, rows)
    T["Tab00_run_status"] = (h, rows)


def write_xlsx(T, out):
    from openpyxl import Workbook
    wb = Workbook()
    wb.remove(wb.active)
    for name, (h, rows) in T.items():
        ws = wb.create_sheet(name[:31])
        ws.append(h)
        for r in rows:
            ws.append([("" if v is None else v) for v in r])
    wb.save(os.path.join(out, "CN_results_tables.xlsx"))


def main(parsed, out, *reruns):
    os.makedirs(out, exist_ok=True)
    rerun = reruns[0] if reruns else None
    D = Data(load(parsed, reruns))
    T = {}
    status_table(D, out, T)
    fig_validation(D, out, T)
    dAB = fig_wf(D, out, T)
    fig_jv(D, out)
    fig_mechanism(D, out, T)
    fig_thickness(D, out, T)
    fig_doping(D, out, T)
    fig_interfaces(D, out, T)
    fig_diagnostics(D, out, T)
    fig_cv(rerun, out, T)
    fig_bands(reruns, out, T)
    tables_robustness(D, out, T)
    write_xlsx(T, out)
    print("max |PCE(CN, set A) - PCE(CN, set B)| =", dAB)


if __name__ == "__main__":
    main(*sys.argv[1:])
