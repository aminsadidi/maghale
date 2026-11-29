"""Supervisor meeting 2026-11-29: rod length and emitter angle around a single rod, in the style of the 2017 paper (tau_ab).
  (1) rod length: single rod S_L<L>_E_H4 (L = 215, 245, 275, 305, 335; emitter on the axis, h = 4..40 nm) and dimer
      (existing sweeps tri2_L<L>[_G<g>], mesh 5 nm, plus L275_G<g>_H4) -> tau_ab(1550) and peak wavelength vs L
  (2) angle: single rod S_L275_W<s>_H4, emitter at s = 5, 10 nm from the gold surface, polar angle 0 (on the axis, facing the tip)
      ... 90 deg (beside the tip cap) and along the side of the cylinder (s30, s60 nm behind the cap centre, smid = rod centre)
tau_ab = 1 / (A + Gamma_T) ~ 1 / Gamma_T (weak driving), Gamma_T = Gamma0 Fp, tau0 = 1.5 ns at 1550 nm.
usage: python isi/analysis/length_angle.py -> isi/results/length_angle.json, isi/figures/fig_p7_length.png, fig_p8_angle.png"""
import os, json, sys
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from dist_study import series, peak  # noqa: E402
from paper_style import gamma0, paper_tau_ab, TAU0  # noqa: E402
RES = os.path.join(HERE, '..', 'results'); FIG = os.path.join(HERE, '..', 'figures')
plt.rcParams.update({'font.size': 10.5, 'savefig.bbox': 'tight', 'savefig.dpi': 170, 'axes.grid': True, 'grid.alpha': 0.3})
OM = 0.1 * gamma0(1550.0)


def tab(d, col, lam=1550.0):
    Fp = float(np.interp(lam, d['lambda_nm'], d[col])); return Fp, 1e3 * paper_tau_ab(gamma0(lam) * Fp, OM)[0]


def main():
    out = dict(single={}, dimer={}, angle={})
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.4))
    # single rod lengths
    Ls = [215, 245, 275, 305, 335]; cm = plt.get_cmap('plasma')
    for h, c in zip((5, 10, 20), ('#1f4e9c', '#2a7a4b', '#9a5b00')):
        hh = 4 if h == 5 else h; xs, ys, pk = [], [], []
        for L in Ls:
            d = series(f'S_L{L}_E_H4')
            if d is None or len(d) < 41: continue
            Fp, t = tab(d, f'Fp_x_h{hh}'); xs.append(L); ys.append(t); pk.append(peak(d['lambda_nm'], d[f'Fp_x_h{hh}'])[0])
            out['single'].setdefault(str(L), {})[hh] = dict(Fp1550=Fp, tau_ab_ps=t, lam_peak=pk[-1])
        if xs:
            ax[0].semilogy(xs, ys, '-o', c=c, lw=2, label=f'single rod, h = {hh} nm')
            if h == 10: ax[2].plot(xs, pk, '-o', c='#1f4e9c', lw=2, label='single rod (h = 10)')
    # dimer lengths (gap centre)
    sets = {10: [('L215_G10', 215), ('L235_G10', 235), ('L275_G10_H4', 275)], 20: [('L240_G20', 240), ('L255_G20', 255), ('L275_G20_H4', 275)],
            40: [('L240', 240), ('L260', 260), ('L270', 270), ('L275_G40_H4', 275), ('L280', 280)]}
    for g, c in zip((10, 20, 40), ('#7a1f1f', '#b8892a', '#e0a96d')):
        xs, ys, pk = [], [], []
        for st, L in sets[g]:
            d = series(st)
            if d is None: continue
            Fp, t = tab(d, 'Fp_x_c'); xs.append(L); ys.append(t); pk.append(peak(d['lambda_nm'], d['Fp_x_c'])[0])
            out['dimer'].setdefault(str(g), {})[L] = dict(Fp1550=Fp, tau_ab_ps=t, lam_peak=pk[-1], stem=st)
        ax[1].semilogy(xs, ys, '-s', c=c, lw=2, label=f'dimer, gap {g} nm (h = {g//2})')
        ax[2].plot(xs, pk, '-s', c=c, lw=2, label=f'dimer, gap {g} nm')
    ax[0].set_title('(a) single rod: tau_ab at 1550 nm vs rod length', fontsize=10.5); ax[1].set_title('(b) dimer: tau_ab at 1550 nm vs arm length', fontsize=10.5)
    ax[2].axhline(1550, c='0.4', ls=':'); ax[2].set_title('(c) wavelength of the Purcell peak', fontsize=10.5); ax[2].set_ylabel('peak wavelength (nm)')
    for a in ax: a.set_xlabel('rod length L (nm)'); a.legend(fontsize=8.5)
    ax[0].set_ylabel('tau_ab (ps)'); ax[1].set_ylabel('tau_ab (ps)')
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_p7_length.png')); plt.close(fig)

    # angle scan
    fig, ax = plt.subplots(1, 2, figsize=(12.5, 4.4))
    labs = ['t0', 't15', 't30', 't45', 't60', 't75', 't90', 's30', 's60', 'smid']
    xt = list(range(len(labs))); names = ['0', '15', '30', '45', '60', '75', '90', 'side\n30 nm', 'side\n60 nm', 'side\ncentre']
    for s, mk in ((5, 'o'), (10, 's')):
        d = series(f'S_L275_W{s}_H4')
        if d is None or len(d) < 41: continue
        for dip, c, lab in (('x', '#9a3412', 'x (along the axis)'), ('y', '#1f4e9c', 'y (in plane, perpendicular)'), ('z', '#2a7a4b', 'z (out of plane)')):
            ts = [tab(d, f'Fp_{dip}_{p}')[1] for p in labs]; Fps = [tab(d, f'Fp_{dip}_{p}')[0] for p in labs]
            ax[0].semilogy(xt, ts, '-' + mk, c=c, lw=1.8, ms=5, alpha=1 if s == 5 else 0.55, label=f'{lab}, s = {s} nm')
            out['angle'][f'{s}|{dip}'] = dict(zip(labs, [dict(Fp=F, tau_ab_ps=t) for F, t in zip(Fps, ts)]))
            # radial dipole (normal to the surface) needs the off-diagonal G; not available -> x,y,z only
        eta = [float(np.interp(1550, d['lambda_nm'], d[f'T_x_{p}'] / d[f'Fp_x_{p}'])) for p in labs]
        ax[1].plot(xt, [100 * e for e in eta], '-' + mk, c='#9a3412', lw=1.8, label=f'x dipole, s = {s} nm')
        eta = [float(np.interp(1550, d['lambda_nm'], d[f'T_y_{p}'] / d[f'Fp_y_{p}'])) for p in labs]
        ax[1].plot(xt, [100 * e for e in eta], '--' + mk, c='#1f4e9c', lw=1.8, label=f'y dipole, s = {s} nm')
    ax[0].axhline(1e3 * TAU0, c='0.5', lw=1)
    for a in ax: a.set_xticks(xt); a.set_xticklabels(names, fontsize=8.5); a.set_xlabel('polar angle around the tip cap (deg)  /  position on the side')
    ax[0].set_ylabel('tau_ab at 1550 nm (ps)'); ax[0].legend(fontsize=7.5, ncol=2); ax[0].set_title('(a) antibunching time vs emitter position', fontsize=10.5)
    ax[1].set_ylabel('antenna efficiency T/Fp at 1550 nm (%)'); ax[1].legend(fontsize=8); ax[1].set_title('(b) radiative efficiency', fontsize=10.5)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_p8_angle.png')); plt.close(fig)
    json.dump(out, open(os.path.join(RES, 'length_angle.json'), 'w'), indent=1)
    print(json.dumps(out['dimer'], indent=0)[:1500])


if __name__ == '__main__':
    main()
