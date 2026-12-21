"""Laterally inhomogeneous conversion: the measured spot (mm) averages regions where the silver has been converted and regions where it
has not. R_after = (1 - f) R_unconverted + f R_converted (incoherent average; the regions are much larger than the wavelength).
For each converted 3D state (realisation means, same realisations as the as-deposited device) the converted fraction f is fitted to the
measured change of the spectrum, after aligning the simulated as-deposited dip with the measured one (rigid wavelength shift).
Outputs: fitted f, the dip shift, dip-depth change and rise at the old dip of the mixture, for PBS and VLP 10 ng/mL.
usage: python tamm/analysis/inhomog.py -> tamm/results/inhomog.json, tamm/figures/fig_r11_inhomog.png"""
import json, os, sys
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); sys.path.insert(0, HERE)
import device3d_full as D, mechanisms3d as M, round9 as R9  # noqa: E402
plt.rcParams.update({'font.size': 10.5, 'axes.linewidth': 0.9, 'xtick.direction': 'in', 'ytick.direction': 'in', 'legend.frameon': False,
                     'savefig.bbox': 'tight', 'savefig.dpi': 200, 'axes.grid': True, 'grid.color': '#ecebe6'})
lam = D.lam
CAND = [('H_fT100agcl', 'top TiO2 pores AgCl'), ('H_fTS100agcl', 'top TiO2 + SiO2 pores AgCl'),
        ('K_fT100_ig20', 'top TiO2 pores AgCl + 20 nm interlayer'), ('K_fTS100_ig10', 'top TiO2 + SiO2 pores AgCl + 10 nm interlayer'),
        ('K_fT100_ig20_amo1', 'pores + interlayer + amorphised Ag'),
        ('Q_m100', 'mass-consistent: pores AgCl, Ag thinned 33 -> 19 nm'), ('Q_m100v', 'mass-consistent: pores AgCl, Ag dissolved (voids 50 %)'),
        ('Q_m100ig10', 'mass-consistent: pores + 10 nm interlayer, Ag 33 -> 15 nm')]


def mean(prefix, seeds=(1, 2)):
    rs = [D.load(f'{prefix}_s{s}_x') for s in seeds]; rs = [r for r in rs if r]
    return (np.mean([r[0] for r in rs], 0), len(rs)) if len(rs) == len(seeds) else (None, len(rs))


def metrics(Rb, Ra):
    (l0, r0), (l1, r1) = M.dip(lam, Rb, 590, 845), M.dip(lam, Ra, 590, 845)
    return dict(dlam=float(l1 - l0), dR=float(100 * (r1 - r0)), rise=float(100 * (np.interp(l0, lam, Ra) - r0)))


def main():
    meas = R9.measured(); base, _ = mean('H_base')
    lb, _ = M.dip(lam, base, 590, 845)
    out = {}
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.6), sharey=True)
    for j, (k, m) in enumerate(meas.items()):
        shift = m['dip0'] - lb                                      # align the simulated as-deposited dip with the measured one
        sh = lambda R: np.interp(lam - shift, lam, R)
        dm = m['after'] - m['before']; w = (lam >= 560) & (lam <= 840)
        out[k] = dict(measured=dict(dlam=m['dlam'], dR=m['dR'], rise=m['rise']), fits={})
        axs[j].plot(lam, 100 * dm, c='k', lw=2.2, label='measured change (after - before)')
        for tag, lab in CAND:
            conv, n = mean(tag)
            if conv is None: continue
            dc = sh(conv) - sh(base)
            f = float(np.clip(np.sum(dc[w] * dm[w]) / np.sum(dc[w] ** 2), 0, 1))       # least squares for the mixing fraction
            mix = (1 - f) * base + f * conv
            rms = float(100 * np.sqrt(np.mean((f * dc[w] - dm[w]) ** 2)))
            v = dict(label=lab, f=f, rms=rms, **metrics(base, mix), full=metrics(base, conv))
            out[k]['fits'][tag] = v
            print(f"{k:13s} {lab:52s} f = {f:.2f}  rms {rms:4.1f} %  mixture: dlam {v['dlam']:+5.1f} nm, dR {v['dR']:+5.1f} %, rise {v['rise']:+5.1f} %"
                  f"   (fully converted: {v['full']['dlam']:+.0f} nm, {v['full']['dR']:+.0f} %)")
        best = min(out[k]['fits'].items(), key=lambda kv: kv[1]['rms'])
        conv, _ = mean(best[0]); f = best[1]['f']
        axs[j].plot(lam, 100 * f * (sh(conv) - sh(base)), c='#2a7a4b', lw=1.8, label=f"model: {f:.0%} converted ({best[1]['label']})")
        axs[j].plot(lam, 100 * (sh(conv) - sh(base)), c='#2a7a4b', lw=1, ls=':', label='same, fully converted')
        print(f"   measured {k}: dlam {m['dlam']:+.0f} nm, dR {m['dR']:+.1f} %, rise {m['rise']:+.0f} %   best: {best[0]}")
        axs[j].axhline(0, c='0.6', lw=0.8); axs[j].set_xlim(540, 850); axs[j].set_xlabel('wavelength (nm)')
        axs[j].set_title(f'({"ab"[j]}) {k}: change of R', loc='left'); axs[j].legend(fontsize=8)
    axs[0].set_ylabel('R(after) - R(before) (%)')
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, 'figures', 'fig_r11_inhomog.png')); plt.close(fig)
    json.dump(out, open(os.path.join(ROOT, 'results', 'inhomog.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
