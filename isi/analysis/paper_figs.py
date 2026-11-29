"""Figures laid out like Bagheri Harouni & Rafieian Najaf Abadi, Plasmonics 12, 1 (2017), for gold nanorods at telecom wavelengths
(paper regime: CW weak Rabi driving, adiabatic coherence; Gamma_T from the BEM Green function; tau0 = 1.5 ns at 1550 nm).
  fig_q1  single rod: tau_ab vs distance, (a) three emission wavelengths, (b) rod lengths           [paper Fig. 2]
  fig_q2  single rod: g2(tau), (a) distances, (b) rod lengths                                       [paper Fig. 3]
  fig_q3  dimer: tau_ab vs emitter position inside the gap, (a) x dipole (b) z dipole, wavelengths  [paper Fig. 4]
  fig_q4  dimer: g2(tau), (a) x dipole (b) z dipole, wavelengths                                   [paper Fig. 5]
  fig_q5  dimer: tau_ab vs position in the gap for several gaps (x, z)                             [paper Figs. 6-7]
  fig_q6  excitation and brightness: local field (reciprocity), saturation, photon rate            [new]
usage: python isi/analysis/paper_figs.py -> isi/figures/fig_q*.png, isi/results/paper_figs.json"""
import os, sys, json
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from dist_study import series, load  # noqa: E402
from paper_style import gamma0, paper_tau_ab, paper_g2, exact_g2, TAU0, HB  # noqa: E402
from qmodel import na_fraction_dipole  # noqa: E402
RES = os.path.join(HERE, '..', 'results'); FIG = os.path.join(HERE, '..', 'figures'); EX = os.path.join(RES, 'bem_extra')
plt.rcParams.update({'font.size': 11, 'savefig.bbox': 'tight', 'savefig.dpi': 170, 'axes.grid': False,
                     'xtick.direction': 'in', 'ytick.direction': 'in', 'xtick.top': True, 'ytick.right': True})
OM = 0.1 * gamma0(1550.0)
LS = {1450: ('-', '#1f3b8f'), 1550: ('--', '#2a7a4b'), 1650: (':', '#b2182b')}
HS = [4, 6, 8, 10, 12, 15, 20, 25, 30, 40]


def tab_at(d, col, lam):
    return float(np.interp(lam, d['lambda_nm'], d[col]))


def tau(d, dip, s, lam=1550.0):
    Fp = tab_at(d, f'Fp_{dip}_{s}', lam); return 1e3 * paper_tau_ab(gamma0(lam) * Fp, OM)[0]


def panel(a, lab):
    a.text(0.04, 0.92, lab, transform=a.transAxes, fontsize=15, fontweight='bold')


def main():
    out = {}
    S = series('S_L275_E_H4')
    # ---------------- Q1
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.3))
    for lam, (ls, c) in LS.items():
        ax[0].plot(HS, [tau(S, 'x', f'h{h}', lam) for h in HS], ls, c=c, lw=2, label=f'lambda = {lam} nm')
    Ls = [215, 245, 275, 305, 335]; cm = plt.get_cmap('viridis'); out['single_length'] = {}
    for j, L in enumerate(Ls):
        d = S if L == 275 else series(f'S_L{L}_E_H4')
        if d is None or len(d) < 41: continue
        ys = [tau(d, 'x', f'h{h}') for h in HS]; out['single_length'][L] = ys
        pk = d['lambda_nm'][np.argmax(d['Fp_x_h10'])]
        ax[1].plot(HS, ys, '-', c=cm(j / 4), lw=2, label=f'L = {L} nm (peak {pk:.0f} nm)')
    for a in ax: a.set_xlabel('h (nm)'); a.set_ylabel('tau_ab (ps)'); a.legend(fontsize=9, frameon=False, loc='lower right')
    panel(ax[0], 'a'); panel(ax[1], 'b')
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_q1_single_tauab.png')); plt.close(fig)
    out['single_lambda'] = {lam: [tau(S, 'x', f'h{h}', lam) for h in HS] for lam in LS}

    # ---------------- Q2
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.3))
    t = np.linspace(0, 260, 1200)
    for h, ls, c in ((10, '-', '#b2182b'), (20, '--', '#2a7a4b'), (40, '-.', '#1f3b8f')):
        GT = gamma0(1550) * tab_at(S, f'Fp_x_h{h}', 1550); g = paper_g2(t * 1e-3, GT, OM)
        ax[0].plot(np.r_[-t[::-1], t], np.r_[g[::-1], g], ls, c=c, lw=2, label=f'h = {h} nm')
    t2 = np.linspace(0, 60, 1200)
    for j, L in enumerate(Ls):
        d = S if L == 275 else series(f'S_L{L}_E_H4')
        if d is None or len(d) < 41: continue
        GT = gamma0(1550) * tab_at(d, 'Fp_x_h10', 1550); g = paper_g2(t2 * 1e-3, GT, OM)
        ax[1].plot(np.r_[-t2[::-1], t2], np.r_[g[::-1], g], '-', c=cm(j / 4), lw=2, label=f'L = {L} nm')
    for a in ax: a.set_xlabel('tau (ps)'); a.set_ylabel('g2(tau)'); a.set_ylim(0, 1.03); a.axvline(0, c='k', lw=0.8); a.legend(fontsize=9, frameon=False, loc='lower right')
    panel(ax[0], 'a'); panel(ax[1], 'b')
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_q2_single_g2.png')); plt.close(fig)

    # ---------------- Q3 / Q5: dimer, position inside the gap (L = 270, mesh-test wavelengths 1310, 1480, 1550, 1660 nm)
    P = {}
    for g in (10, 20, 40, 60):
        f = os.path.join(EX, f'tri2_L270_G{g}_P_H4_M.csv')
        if os.path.exists(f): P[g] = load(f)
    def pos_curve(d, g, dip, lam):
        labs = sorted({c.split('_')[-1] for c in d.dtype.names if c.startswith(f'Fp_{dip}_h')}, key=lambda s: float(s[1:]))
        hs = np.array([float(s[1:]) for s in labs]); xs = g / 2 - hs
        i = int(np.argmin(abs(d['lambda_nm'] - lam)))
        ta = np.array([1e3 * paper_tau_ab(gamma0(lam) * d[f'Fp_{dip}_{s}'][i], OM)[0] for s in labs])
        o = np.argsort(xs); xs, ta = xs[o], ta[o]
        return np.r_[-xs[::-1], xs[1:]] if xs[0] == 0 else np.r_[-xs[::-1], xs], np.r_[ta[::-1], ta[1:]] if xs[0] == 0 else np.r_[ta[::-1], ta]
    LM = {1480: ('-', '#1f3b8f'), 1550: ('--', '#2a7a4b'), 1660: (':', '#b2182b')}
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.3)); out['dimer_pos'] = {}
    for k, dip in enumerate('xz'):
        for lam, (ls, c) in LM.items():
            X, Y = pos_curve(P[20], 20, dip, lam); ax[k].plot(X, Y, ls, c=c, lw=2, label=f'lambda = {lam} nm')
            out['dimer_pos'][f'{dip}|{lam}'] = dict(x=list(map(float, X)), tau_ps=list(map(float, Y)))
        ax[k].set_xlabel('emitter position from the gap centre (nm)'); ax[k].set_ylabel('tau_ab (ps)'); ax[k].legend(fontsize=9, frameon=False)
        ax[k].text(0.5, 0.9, 'dipole along x (rod axis)' if dip == 'x' else 'dipole along z (perpendicular)', transform=ax[k].transAxes, ha='center', fontsize=10)
    panel(ax[0], 'a'); panel(ax[1], 'b')
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_q3_dimer_position.png')); plt.close(fig)

    fig, ax = plt.subplots(1, 2, figsize=(12, 4.3))
    cg = {10: '#7a1f1f', 20: '#b8892a', 40: '#2a7a4b', 60: '#1f3b8f'}
    for k, dip in enumerate('xz'):
        for g in sorted(P):
            X, Y = pos_curve(P[g], g, dip, 1550); ax[k].plot(X, Y, '-', c=cg[g], lw=2, label=f'gap {g} nm')
        ax[k].set_xlabel('emitter position from the gap centre (nm)'); ax[k].set_ylabel('tau_ab (ps)'); ax[k].legend(fontsize=9, frameon=False)
        if dip == 'x': ax[k].set_yscale('log')
        ax[k].text(0.5, 0.92, 'x dipole' if dip == 'x' else 'z dipole', transform=ax[k].transAxes, ha='center', fontsize=10)
    panel(ax[0], 'a'); panel(ax[1], 'b')
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_q5_dimer_gaps.png')); plt.close(fig)

    # ---------------- Q4: dimer g2, x vs z (gap 40 centre, L275, H4), wavelengths
    Dm = series('L275_G40_H4')
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.3))
    for k, (dip, tm) in enumerate((('x', 30), ('z', 6000))):
        tt = np.linspace(0, tm, 1500)
        for lam, (ls, c) in LS.items():
            GT = gamma0(lam) * tab_at(Dm, f'Fp_{dip}_c', lam); g = paper_g2(tt * 1e-3, GT, OM)
            ax[k].plot(np.r_[-tt[::-1], tt], np.r_[g[::-1], g], ls, c=c, lw=2, label=f'lambda = {lam} nm')
        ax[k].set_xlabel('tau (ps)'); ax[k].set_ylabel('g2(tau)'); ax[k].set_ylim(0, 1.03); ax[k].legend(fontsize=9, frameon=False, loc='lower right')
        ax[k].text(0.5, 0.92, 'x dipole' if dip == 'x' else 'z dipole', transform=ax[k].transAxes, ha='center', fontsize=10)
    panel(ax[0], 'a'); panel(ax[1], 'b')
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_q4_dimer_g2.png')); plt.close(fig)

    # ---------------- Q6: excitation (local field by reciprocity) and brightness
    f0 = na_fraction_dipole(0.9)
    def K2(d, s, dip='x', lam=1550.0):
        return tab_at(d, f'T_{dip}_{s}', lam) * tab_at(d, f'f_zNA0.9_{dip}_{s}', lam) / f0
    struct = [('single rod', S, [f'h{h}' for h in HS], HS, '#1f3b8f')]
    for name, fmt, c in (('dimer', 'L275_G{g}_H4', '#b8892a'), ('trimer', 'L275_R295_A0_Y160_G{g}_H4', '#9a3412')):
        ds = [(series('L275_R295_A0_Y160_H4') if (name == 'trimer' and g == 40) else series(fmt.format(g=g))) for g in (10, 20, 30, 40, 60, 80)]
        struct.append((name, ds, ['c'] * 6, [5, 10, 15, 20, 30, 40], c))
    fig, ax = plt.subplots(1, 3, figsize=(15.5, 4.3)); out['bright'] = {}
    for name, d, labs, hs, c in struct:
        dd = d if isinstance(d, list) else [d] * len(labs)
        k2 = [K2(x, s) for x, s in zip(dd, labs)]; Fp = [tab_at(x, f'Fp_x_{s}', 1550) for x, s in zip(dd, labs)]
        eta = [tab_at(x, f'T_x_{s}', 1550) / F for x, s, F in zip(dd, labs, Fp)]; fz = [tab_at(x, f'f_zNA0.9_x_{s}', 1550) for x, s in zip(dd, labs)]
        Rsat = [e * gamma0(1550) * F / 2 * f for e, F, f in zip(eta, Fp, fz)]          # 1/ns, collected in NA 0.9 at saturation
        Rlow = [e * 4 * kk * OM ** 2 / (gamma0(1550) * F) * f for e, kk, F, f in zip(eta, k2, Fp, fz)]   # weak drive, Om_loc = K Om
        R0sat = gamma0(1550) / 2 * f0; R0low = 4 * OM ** 2 / gamma0(1550) * f0
        ax[0].semilogy(hs, k2, '-o', c=c, ms=4, lw=2, label=name)
        ax[1].semilogy(hs, np.array(Rsat) / R0sat, '-o', c=c, ms=4, lw=2, label=name)
        ax[2].plot(hs, np.array(Rlow) / R0low, '-o', c=c, ms=4, lw=2, label=name)
        out['bright'][name] = dict(h=hs, K2=k2, Rsat_rel=list(np.array(Rsat) / R0sat), Rlow_rel=list(np.array(Rlow) / R0low))
    ax[0].set_ylabel('|K|^2 = |E_loc / E_inc|^2 (reciprocity)'); ax[1].set_ylabel('saturated photon rate into NA 0.9 / free emitter')
    ax[2].set_ylabel('weak-drive photon rate into NA 0.9 / free emitter'); ax[2].axhline(1, c='0.5', lw=1)
    for a, l in zip(ax, 'abc'): a.set_xlabel('h (nm)'); a.legend(fontsize=9, frameon=False); panel(a, l)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_q6_brightness.png')); plt.close(fig)
    json.dump(out, open(os.path.join(RES, 'paper_figs.json'), 'w'), indent=1, default=float)
    for name in out['bright']: print(name, [round(x, 1) for x in out['bright'][name]['K2']], [round(x, 2) for x in out['bright'][name]['Rlow_rel']], [round(x) for x in out['bright'][name]['Rsat_rel']])
    print('single lengths', {L: round(v[3], 2) for L, v in out['single_length'].items()})


if __name__ == '__main__':
    main()
