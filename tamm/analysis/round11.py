"""Round 11: mass-consistent conversion, amorphisation points (device + Ag on glass), grid convergence of the best combination,
and predicted spectra from the film side (light from air) that the authors can measure on their samples.
usage: python tamm/analysis/round11.py -> tamm/results/round11.json, tamm/figures/fig_r11_*.png"""
import json, os, sys
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.interpolate import CubicSpline
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); sys.path.insert(0, HERE)
import device3d_full as D, mechanisms3d as M  # noqa: E402
plt.rcParams.update({'font.size': 10.5, 'axes.linewidth': 0.9, 'xtick.direction': 'in', 'ytick.direction': 'in', 'legend.frameon': False,
                     'savefig.bbox': 'tight', 'savefig.dpi': 200, 'axes.grid': True, 'grid.color': '#ecebe6'})
lam = D.lam; LO, HI = 590, 845


def paired(tag, base='H_base', seeds=(1, 2)):
    v = []
    for s in seeds:
        a, b = D.load(f'{tag}_s{s}_x'), D.load(f'{base}_s{s}_x')
        if a and b:
            (l0, r0), (l1, r1) = M.tamm_dip(lam, b[0]), M.tamm_dip(lam, a[0])
            v.append((l1 - l0, 100 * (r1 - r0), 100 * (np.interp(l0, lam, a[0]) - r0)))
    v = np.array(v)
    return dict(dlam=v[:, 0].tolist(), dR=v[:, 1].tolist(), rise=v[:, 2].tolist(), dlam_mean=float(v[:, 0].mean()), dR_mean=float(v[:, 1].mean()),
                rise_mean=float(v[:, 2].mean()))


def film_side(n):
    """light from air onto the silver: thick glass back face added incoherently on the transmitted side (R unchanged at first order:
    the back-face reflection returns through the device, R_tot = R + T^2 rb / (1 - rb R') with R' ~ R from the glass side; we add the
    simple single-pass term T^2 rb, a < 1 % correction)"""
    p = os.path.join(ROOT, 'results', 'meep', n + '.npz')
    if not os.path.exists(p): return None
    o = np.load(p); l = o['lam'] * 1000; s = np.argsort(l); l = l[s]; R, T = o['R'][s], o['T'][s]
    rb = ((1.52 - 1) / 2.52) ** 2
    return CubicSpline(l, R + T ** 2 * rb)(lam), CubicSpline(l, T * (1 - rb))(lam)


def main():
    out = {}
    print('== mass-consistent conversion (paired with the as-deposited device, same realisations)')
    for tag, lab in (('Q_m50', 'pores of top TiO2 50 % AgCl, Ag 33 -> 26 nm'), ('Q_m100', 'pores of top TiO2 100 % AgCl, Ag 33 -> 19 nm (thinning)'),
                     ('Q_m100v', 'pores of top TiO2 100 % AgCl, same Ag lost by dissolution (voids 50 %)'),
                     ('Q_m100ig10', 'pores + 10 nm interlayer, Ag 33 -> 15 nm')):
        v = paired(tag); v['label'] = lab; out[tag] = v
        print(f"  {lab:70s} shift {v['dlam_mean']:+6.1f} nm {['%+.0f' % x for x in v['dlam']]}  dR {v['dR_mean']:+5.1f} %  rise {v['rise_mean']:+5.1f} %")
    print('== amorphisation (device)')
    for tag, lab in (('Q_am_wp95_g15', 'wp x0.95, +0.15 eV'), ('Q_am_wp100_g50', 'wp x1.0, +0.5 eV'), ('Q_am_wp85_g0', 'wp x0.85, +0 eV'),
                     ('H_amo1', 'wp x0.9, +0.3 eV'), ('H_amo2', 'wp x0.8, +0.6 eV')):
        v = paired(tag); v['label'] = lab; out[tag] = v
        print(f"  {lab:22s} shift {['%+.0f' % x for x in v['dlam']]} nm  dR {['%+.0f' % x for x in v['dR']]} %")
    band = (lam >= 450) & (lam <= 700); g = {}
    for tag in ('QG_am_wp95_g15', 'QG_am_wp100_g50', 'QG_am_wp85_g0', 'HG_amo1', 'HG_amo2', 'HG_t80', 'HG_t60'):
        v = []
        for s in (1, 2):
            a, b = M.load(f'{tag}_s{s}_x'), M.load(f'LG_base_s{s}_bottom_x')
            if a and b: v.append(100 * np.mean((M.glass_side(np.interp(lam, a['lam'], a['R'])) - M.glass_side(np.interp(lam, b['lam'], b['R'])))[band]))
        g[tag] = (float(np.mean(v)), float(np.std(v)))
    out['glass'] = g
    print('== Ag on glass, mean dR 450-700 nm (measured PBS -5.5 %, VLP -12.1 %):', {k: f'{a:+.1f}+-{b:.1f}' for k, (a, b) in g.items()})
    print('== grid convergence, P = 0.4 um, best combination (top TiO2 pores AgCl + 20 nm AgCl interlayer) vs as deposited')
    cv = {}
    for res in (200, 300):
        v = paired('Q_cv_best_r%d' % res, base='Q_cv_base_r%d' % res); cv[res] = v
        print(f"  grid {1000/res:.1f} nm: shift {v['dlam_mean']:+.1f} nm {['%+.0f' % x for x in v['dlam']]}, dR {v['dR_mean']:+.1f} %, rise {v['rise_mean']:+.1f} %")
    out['grid'] = cv
    # film-side predictions
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.4))
    pred = {}
    for tag, lab, c in (('base', 'as deposited', 'k'), ('best', 'converted: pores AgCl + 20 nm interlayer', '#2a7a4b'),
                        ('m100', 'converted, mass-consistent (Ag 33 -> 19 nm)', '#1f4e9c')):
        rs = [film_side(f'Q_top_{tag}_s{s}_x') for s in (1, 2)]; rs = [r for r in rs if r]
        R = np.mean([r[0] for r in rs], 0); T = np.mean([r[1] for r in rs], 0)
        b = [D.load(f'Q_top_{tag}_s{s}_x') for s in ()]
        ax[0].plot(lam, 100 * R, c=c, lw=2, label=lab); ax[1].plot(lam, 100 * T, c=c, lw=2, label=lab)
        lmin = lam[(lam > 520) & (lam < 845)][np.argmin(R[(lam > 520) & (lam < 845)])]
        pred[tag] = dict(R_min_lam=float(lmin), R_min=float(R[(lam > 520) & (lam < 845)].min()), R_550=float(np.interp(550, lam, R)), R_700=float(np.interp(700, lam, R)),
                         T_max_lam=float(lam[np.argmax(np.where((lam > 520) & (lam < 845), T, -1))]), T_max=float(T[(lam > 520) & (lam < 845)].max()))
        print(f"  film side, {lab:45s}: R minimum {pred[tag]['R_min_lam']:.0f} nm ({100*pred[tag]['R_min']:.0f} %), T maximum {pred[tag]['T_max_lam']:.0f} nm ({100*pred[tag]['T_max']:.0f} %)")
    out['film_side'] = pred
    for a, t in zip(ax, ('(a) predicted reflectance, light from the silver (air) side', '(b) predicted transmittance')):
        a.set_xlim(450, 850); a.set_ylim(0, 100); a.set_xlabel('wavelength (nm)'); a.set_ylabel('%'); a.set_title(t, loc='left', fontsize=10.5); a.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, 'figures', 'fig_r11_filmside.png')); plt.close(fig)
    json.dump(out, open(os.path.join(ROOT, 'results', 'round11.json'), 'w'), indent=1, default=float)


if __name__ == '__main__':
    main()
