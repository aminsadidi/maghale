"""
Validation figure: J-V of this work's SCAPS reconstruction of the Stanic et al. (2022) cell over the reference paper's own
curves. The reference curves (experiment and the paper's SCAPS fit) were digitized from Fig. 2 of Stanic et al.,
Materials 15 (2022) 7310 (raster of the published figure; axes calibrated on the tick marks, 0.005 V bins).
Check of the digitizing against the paper's Table 2: experiment Jsc 20.36 (20.44), Voc 0.935 (0.93), FF 58.1 (57.62),
PCE 11.06 (11.00); paper's fit Jsc 20.75 (20.80), Voc 0.95 (0.94), FF 54.3 (54.29), PCE 10.71 (10.72).
usage: python fig_validation_overlay.py <out_dir>
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference_data")
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "legend.frameon": False, "savefig.dpi": 300,
                     "savefig.bbox": "tight"})


def jv(fn):
    d = pd.read_csv(os.path.join(HERE, fn))
    d["J"] = -d["J"]
    return d[d.J > -0.3]


def main(out):
    ex = pd.read_csv(os.path.join(HERE, "Stanic2022_Fig2_experiment_digitized.csv"))
    rf = pd.read_csv(os.path.join(HERE, "Stanic2022_Fig2_SCAPSfit_digitized.csv"))
    b0, b20 = jv("CN_V_Stanic2022.iv.csv"), jv("CN_Z_OPT_VAL_Rf20_Rb00.iv.csv")
    fig, ax = plt.subplots(figsize=(5.6, 4.2))
    e = ex.iloc[::4]
    ax.plot(e.V_V, e.J_mAcm2, "D", ms=4, color="k", label="Experiment (Stanić 2022, Fig. 2, digitized)")
    r = rf.iloc[::4]
    ax.plot(r.V_V, r.J_mAcm2, "o", ms=4.5, mfc="white", mec="#1f4fd1", label="SCAPS fit of the reference (digitized)")
    ax.plot(b0.V, b0.J, "-", color="#d62728", lw=2, label="This work, ideal optics")
    ax.plot(b20.V, b20.J, "--", color="#d62728", lw=2, label="This work, 20 % front optical loss")
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 27)
    ax.set_xlabel("V (V)")
    ax.set_ylabel(r"J (mA cm$^{-2}$)")
    ax.legend(fontsize=8, loc="lower left")
    fig.savefig(os.path.join(out, "Fig01_validation_JV.png"))


if __name__ == "__main__":
    main(sys.argv[1])
