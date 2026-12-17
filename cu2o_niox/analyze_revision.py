"""
Tables and figure of the revision runs (make_revision.py / make_revision2.py), from parse_results.py output.
usage: python analyze_revision.py <parsed_dir> <out_dir>
writes Tab16_optics.csv, Tab17_NiOx_setA.csv, Tab18_CuNi_interface.csv, Tab19_sensitivity.csv, Tab20_montecarlo.csv,
       Tab21_montecarlo_summary.csv, Fig15_uncertainty.png. Only converged (ok, or artefact_Voc for PCE) points are used.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
COL = {"CN": "#257de0", "C": "#f47230", "N": "#00b894", "NC": "#f2a600"}
LAB = {"CN": "Cu$_2$O/NiO$_x$", "C": "Cu$_2$O", "N": "NiO$_x$ (B)", "NC": "NiO$_x$/Cu$_2$O (B)"}
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "legend.frameon": False, "savefig.dpi": 300,
                     "savefig.bbox": "tight"})


def main(src, out):
    os.makedirs(out, exist_ok=True)
    d = pd.read_csv(os.path.join(src, "summary_iv.csv"), low_memory=False)
    good = d.status.isin(["ok", "artefact_Voc"])
    d.loc[~good, ["Voc", "Jsc", "FF", "PCE"]] = np.nan
    base = ["struct", "nset", "wf", "status", "Voc", "Jsc", "FF", "PCE"]
    o = d[d.study == "OPT"].copy()
    o["Nt_abs"] = np.where(o.tag.str.contains("Nt13"), 1e13, 1e14)
    o[["struct", "nset", "wf", "Nt_abs", "rf", "rb", "status", "Voc", "Jsc", "FF", "PCE"]].to_csv(
        os.path.join(out, "Tab16_optics.csv"), index=False)
    d[d.study == "AB"][base].to_csv(os.path.join(out, "Tab17_NiOx_setA.csv"), index=False)
    d[d.study == "IFX"][base[:3] + ["Nit", "Et", "sigma"] + base[3:]].to_csv(os.path.join(out, "Tab18_CuNi_interface.csv"), index=False)
    d[d.study == "SEN"][base[:3] + ["case", "value"] + base[3:]].to_csv(os.path.join(out, "Tab19_sensitivity.csv"), index=False)
    m = d[d.study == "MC"].copy()
    m["sample"] = m["sample"].astype(float).astype(int)
    s = pd.read_csv(os.path.join(HERE, "revision_mc_samples.csv"))
    m = m.merge(s, on="sample")
    m[["sample", "struct", "nset", "wf", "status", "Voc", "Jsc", "FF", "PCE"] + list(s.columns[1:])].to_csv(
        os.path.join(out, "Tab20_montecarlo.csv"), index=False)
    rows = []
    for wf in (4.5, 5.1):
        p = m[m.wf == wf].pivot_table(index="sample", columns="struct", values="PCE")
        full = p.dropna()
        r = dict(WF=wf, samples=len(s), all_four_converged=len(full))
        for k in COL:
            r[f"n_{k}"] = int(p[k].count())
            r[f"median_{k}"] = round(p[k].median(), 2)
            r[f"p10_{k}"] = round(p[k].quantile(0.1), 2)
            r[f"p90_{k}"] = round(p[k].quantile(0.9), 2)
        r["CN_best_frac"] = round((full.idxmax(axis=1) == "CN").mean(), 2)
        for k in ("C", "N", "NC"):
            dd = full.CN - full[k]
            r[f"CN_minus_{k}_median"] = round(dd.median(), 2)
            r[f"CN_gt_{k}_frac"] = round((dd > 0.05).mean(), 2)
            r[f"CN_within_{k}_frac"] = round((dd.abs() <= 0.05).mean(), 2)
        rows.append(r)
    pd.DataFrame(rows).to_csv(os.path.join(out, "Tab21_montecarlo_summary.csv"), index=False)
    # ---- figure: (a) PCE distributions, (b) CN - C at 4.5 eV vs NiOx VBM shift
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    rng = np.random.default_rng(1)
    for j, wf in enumerate((4.5, 5.1)):
        for i, k in enumerate(COL):
            v = m[(m.wf == wf) & (m.struct == k)].PCE.dropna().values
            x = j * 5 + i
            ax[0].boxplot(v, positions=[x], widths=0.6, showfliers=False, medianprops=dict(color="k"),
                          boxprops=dict(color=COL[k]), whiskerprops=dict(color=COL[k]), capprops=dict(color=COL[k]))
            ax[0].scatter(x + rng.uniform(-0.18, 0.18, len(v)), v, s=9, color=COL[k], alpha=0.7, zorder=3,
                          label=LAB[k] if j == 0 else None)
    ax[0].set_xticks([1.5, 6.5])
    ax[0].set_xticklabels([r"$\Phi_m$ = 4.5 eV", r"$\Phi_m$ = 5.1 eV"])
    ax[0].set_ylabel("PCE (%)")
    ax[0].legend(fontsize=8, loc="upper left")
    p = m[m.wf == 4.5].pivot_table(index="sample", columns="struct", values="PCE").dropna()
    p = p.join(s.set_index("sample"))
    sc = ax[1].scatter(-p.dchi, p.CN - p.C, c=p.muN, cmap="viridis", s=28)
    ax[1].axhline(0, color="#888", lw=0.8)
    ax[1].set_xlabel(r"shift of NiO$_x$ VBM toward vacuum, $-\Delta\chi$ (eV)")
    ax[1].set_ylabel(r"PCE(Cu$_2$O/NiO$_x$) $-$ PCE(Cu$_2$O) at 4.5 eV (%)")
    cb = fig.colorbar(sc, ax=ax[1])
    cb.set_label(r"log$_{10}$ $\mu_p$(NiO$_x$) (cm$^2$/V s)")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "Fig15_uncertainty.png"))
    print(pd.DataFrame(rows).T.to_string())
    print("corr(-dchi, CN-C) =", round(np.corrcoef(-p.dchi, p.CN - p.C)[0, 1], 2))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
