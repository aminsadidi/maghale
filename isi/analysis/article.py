"""All numbers and figures of the article "single rod and dimer" (isi/paper3), from whatever data are on disk:
  - single rod resonant at 1550 nm: S_L318_E_H4 (distance line) and S_L318_W{5,10}_H4 (angle scan); fallback L = 275
  - single rod resonant at 1320 nm: S_L255_E_H4, S_L255_W10_H4
  - rod-length sweep: S_L{215,245,275,305,335}_E_H4 (+318)
  - dimers with the arm length tuned to 1550 nm for each gap: L{247,259,267,272,280,284}_G{10..80}_P_H4 (position line in
    the gap, full spectra); fallback L275_G<g>_H4 (gap centre only) and L270_G<g>_P_H4_M (4 wavelengths)
  - mesh convergence from the supervisor's PC: isi/results/pc/summary/paper1_mesh.csv (python isi/analysis/ingest_pc.py <zip>)
Writes isi/results/article.json (every number quoted in the text, with the data source) and isi/figures/fig_b*.png.
usage: python isi/analysis/article.py"""
import os, sys, json, glob, re, csv
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from dist_study import series, load, fwhm_E, peak  # noqa: E402
from paper_style import gamma0, paper_tau_ab, paper_g2, exact_g2, width, jitter, pulsed, TAU0, HB  # noqa: E402
from qmodel import na_fraction_dipole  # noqa: E402
RES = os.path.join(HERE, '..', 'results'); FIG = os.path.join(HERE, '..', 'figures'); EX = os.path.join(RES, 'bem_extra')
plt.rcParams.update({'font.family': 'serif', 'font.size': 11, 'savefig.bbox': 'tight', 'savefig.dpi': 220,
                     'xtick.direction': 'in', 'ytick.direction': 'in', 'xtick.top': True, 'ytick.right': True, 'legend.frameon': False})
OM = 0.1 * gamma0(1550.0); F0 = na_fraction_dipole(0.9)
HS = [4, 6, 8, 10, 12, 15, 20, 25, 30, 40]; GAPS = [10, 20, 30, 40, 60, 80]
TUNED = {10: 247, 20: 259, 30: 267, 40: 272, 60: 280, 80: 284}
CS, CD = '#1f3b8f', '#b8892a'


def full(stem):
    d = series(stem); return d if d is not None and len(d) >= 41 else None


def lab(a, s):
    a.text(0.03, 0.93, s, transform=a.transAxes, fontsize=15, fontweight='bold')


def at(d, col, lam=1550.0):
    return float(np.interp(lam, d['lambda_nm'], d[col]))


def tau_ps(Fp, lam=1550.0):
    return 1e3 * paper_tau_ab(gamma0(lam) * Fp, OM)[0]


def point(d, s, dip='x', lam=1550.0):
    Fp = at(d, f'Fp_{dip}_{s}', lam); T = at(d, f'T_{dip}_{s}', lam)
    q = dict(Fp=Fp, eta=T / Fp, tau_ps=tau_ps(Fp, lam), hdelta_ueV=-0.5 * HB * gamma0(lam) * at(d, f'ReG_{dip}_{s}', lam),
             coll=at(d, f'f_zNA0.9_{dip}_{s}', lam), K2=T * at(d, f'f_zNA0.9_{dip}_{s}', lam) / F0)
    q['bright'] = q['eta'] * q['coll']
    return q


def main():
    A = dict(source={})
    # ------------------------------------------------ datasets (with fallbacks)
    S = full('S_L318_E_H4');  A['source']['single'] = 'S_L318_E_H4' if S is not None else 'S_L275_E_H4 (fallback)'
    Ls = 318 if S is not None else 275
    if S is None: S = series('S_L275_E_H4')
    W = {s: full(f'S_L{Ls}_W{s}_H4') for s in (5, 10)}
    W = {s: (v if v is not None else series(f'S_L275_W{s}_H4')) for s, v in W.items()}
    S13 = full('S_L255_E_H4');  W13 = full('S_L255_W10_H4')
    Dm = {}
    for g in GAPS:
        d = full(f'L{TUNED[g]}_G{g}_P_H4')
        if d is not None: Dm[g] = (d, f'h{g // 2:g}', TUNED[g], 'tuned')
        else: Dm[g] = (series(f'L275_G{g}_H4'), 'c', 275, 'L275 fallback')
    A['source']['dimer'] = {g: f'L{v[2]} ({v[3]})' for g, v in Dm.items()}
    A['L_single'] = Ls
    # ------------------------------------------------ single rod numbers
    lamS, _ = peak(S['lambda_nm'], S['Fp_x_h10']); A['single_peak_nm'] = lamS
    A['single'] = {h: point(S, f'h{h}') for h in HS}
    A['single_y'] = {h: point(S, f'h{h}', 'y') for h in (4, 10)}
    A['single_lam'] = {lam: {h: point(S, f'h{h}', 'x', lam) for h in HS} for lam in (1450, 1550, 1650)}
    kap, closed = fwhm_E(S['lambda_nm'], S['Fp_x_h10']); A['single_kappa_meV'] = kap
    A['single_Rsc_max'] = max(4 * gamma0(lamS) * peak(S['lambda_nm'], S[f'Fp_x_h{h}'])[1] * HB * 1e-3 / fwhm_E(S['lambda_nm'], S[f'Fp_x_h{h}'])[0] for h in HS)
    A['lengths'] = {}
    for L in (215, 245, 275, 305, 318, 335):
        d = full(f'S_L{L}_E_H4')
        if d is None: continue
        A['lengths'][L] = dict(tau10=point(d, 'h10')['tau_ps'], peak=peak(d['lambda_nm'], d['Fp_x_h10'])[0])
    A['angle'] = {}
    for s, d in W.items():
        if d is None: continue
        for dip in 'xy':
            A['angle'][f'{s}{dip}'] = {p: point(d, p, dip)['tau_ps'] for p in ('t0', 't45', 't60', 't75', 't90', 'smid')}
        A['angle'][f'{s}eta'] = {p: point(d, p, 'x')['eta'] for p in ('t0', 't90', 'smid')}
    if S13 is not None:
        A['o_band'] = {h: point(S13, f'h{h}', 'x', 1320) for h in (4, 10, 20, 40)}
        A['o_band_peak'] = peak(S13['lambda_nm'], S13['Fp_x_h10'])[0]
    # ------------------------------------------------ dimer numbers (gap centre)
    A['dimer'] = {}
    for g, (d, s, L, src) in Dm.items():
        q = point(d, s); q['peak'] = peak(d['lambda_nm'], d[f'Fp_x_{s}'])[0]; q['L'] = L
        q['z'] = point(d, s, 'z'); kz, _ = fwhm_E(d['lambda_nm'], d[f'Fp_x_{s}']); q['kappa_meV'] = kz
        pk = peak(d['lambda_nm'], d[f'Fp_x_{s}'])[1]; q['Rsc'] = 4 * gamma0(q['peak']) * pk * HB * 1e-3 / kz
        A['dimer'][g] = q
    # ------------------------------------------------ figures
    figs(A, S, W, Dm)
    # ------------------------------------------------ b11 validity and b12 pulsed figures (same structures as the text)
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
    GT = gamma0(1550) * A['single'][10]['Fp']; t = np.linspace(0, 6e3 / GT, 1500)
    ax[0].plot(t, paper_g2(t * 1e-3, GT, OM), 'k-', lw=2, label='Eq. (8)')
    for gd, ls in ((0, '--'), (10, '-.'), (100, ':')):
        ax[0].plot(t, exact_g2(t * 1e-3, GT, OM, 0.0, gd / HB), ls, lw=1.8, label=fr'full, $\hbar\gamma^*$ = {gd} $\mu$eV')
    ax[0].set_xlabel(r'$\tau$ (ps)'); ax[0].set_ylabel(r'$g^{(2)}(\tau)$'); ax[0].legend(fontsize=8.5, loc='lower right')
    rr = np.logspace(-2, 2, 40); tt = np.linspace(0, 20, 4000)
    wr = [width(tt, exact_g2(tt, 1.0, 0.1, 0.0, r)) / width(tt, paper_g2(tt, 1.0, 0.1)) for r in rr]
    ax[1].semilogx(rr, wr, 'k-', lw=2); ax[1].axhline(1, c='0.5', lw=1); ax[1].set_xlabel(r'$\gamma^*/\Gamma_T$'); ax[1].set_ylabel(r'$\tau_{ab}$ (full) / $\tau_{ab}$ (Eq. 8)')
    for fw, mk in ((20, 'o'), (50, 's')):
        for nm, xs, Fs, c in (('single', HS, [A['single'][h]['Fp'] for h in HS], CS), ('dimer', [g // 2 for g in GAPS], [A['dimer'][g]['Fp'] for g in GAPS], CD)):
            vals = []
            for F in Fs:
                G = gamma0(1550) * F; ttt = np.linspace(0, max(10 * fw, 8e3 / G), 6000); vals.append(jitter(ttt, exact_g2(ttt * 1e-3, G, OM), fw)[0])
            ax[2].semilogy(xs, vals, '-' + mk, c=c, ms=4, lw=1.5, label=f'{nm}, {fw} ps')
    ax[2].set_xlabel('h (nm)'); ax[2].set_ylabel(r'recorded $g^{(2)}(0)$'); ax[2].legend(fontsize=8.5, ncol=2)
    for a, sl in zip(ax, 'abc'): lab(a, sl)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_b11_validity.png')); plt.close(fig)
    fws = [20, 50, 100, 200, 400, 800, 1600]; fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.2))
    for nm, F, c, ls in ((f'single rod, h = 10 nm', A['single'][10]['Fp'], CS, '-'), ('dimer, g = 20 nm', A['dimer'][20]['Fp'], CD, '-'), ('dimer, g = 10 nm', A['dimer'][10]['Fp'], CD, '--')):
        G = gamma0(1550) * F; res = [pulsed(G, w * 1e-3, gd=1.0 / HB) for w in fws]
        ax[0].loglog(fws, [r['g20'] for r in res], ls + 'o', c=c, ms=4, lw=1.6, label=nm + fr' ($\tau$ = {1e3 / G:.2f} ps)')
        ax[1].semilogx(fws, [r['I'] for r in res], ls + 'o', c=c, ms=4, lw=1.6, label=nm)
    ax[0].set_ylabel(r'$g^{(2)}(0)$ per pulse'); ax[1].set_ylabel('indistinguishability')
    for a, sl in zip(ax, 'ab'): a.set_xlabel('pulse length (fs)'); a.axvline(200, c='0.5', ls=':', lw=1); lab(a, sl)
    ax[0].legend(fontsize=8.5); fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_b12_pulse.png')); plt.close(fig)
    # ------------------------------------------------ pulsed and validity numbers
    GTs = gamma0(1550) * A['single'][10]['Fp']; GTd = gamma0(1550) * A['dimer'][20]['Fp']
    fws = [20, 200, 1600]
    A['pulse_single'] = [pulsed(GTs, f * 1e-3, gd=1.0 / HB) for f in fws]; A['pulse_dimer'] = [pulsed(GTd, f * 1e-3, gd=1.0 / HB) for f in fws]
    tt = np.linspace(0, 20, 4000); A['adiab_ratio0'] = width(tt, exact_g2(tt, 1.0, 0.1, 0.0, 0.0)) / width(tt, paper_g2(tt, 1.0, 0.1))
    # ------------------------------------------------ mesh convergence from the PC
    A['mesh'] = mesh_table()
    json.dump(A, open(os.path.join(RES, 'article.json'), 'w'), indent=1, default=float)
    print(json.dumps(A['source'], indent=1)); print('single tau h4,10,40:', [round(A['single'][h]['tau_ps'], 2) for h in (4, 10, 40)])
    print('dimer centre tau:', {g: round(q['tau_ps'], 2) for g, q in A['dimer'].items()})


def mesh_table():
    """Fp at 1550 (and 1320 for the O-band rod) versus boundary-element size from the raw files of the PC (isi/results/pc/results/h*/key/lam_*.csv)
    with a Richardson (h^2) estimate of the converged value; works on a partial run too."""
    base = os.path.join(RES, 'pc', 'results'); rows = []
    if not os.path.isdir(base): return rows
    cases = [('L318_R0_single', 'single rod L=318', ['h4', 'h6', 'h10', 'h20'], 1550), ('L255_R0_single', 'single rod L=255', ['h4', 'h10'], 1320),
             ('L275_R0_single', 'single rod L=275', ['h4', 'h10'], 1550), ('L259_R10_dimer', 'dimer g=20, L=259', ['c', 'x5'], 1550),
             ('L272_R20_dimer', 'dimer g=40, L=272', ['c', 'x5'], 1550)]
    for key, name, poss, lam in cases:
        for pos in poss:
            F = {}
            for h in (4, 3, 2.5):
                f = os.path.join(base, f'h{h:g}', key, f'lam_{lam}.csv')
                if os.path.exists(f):
                    d = load(f); col = f'Fp_x_{pos}'
                    if col in d.dtype.names: F[h] = float(d[col][0])
            if len(F) < 2: continue
            hs = np.array(sorted(F)); v = np.array([F[h] for h in hs]); pp = np.polyfit(hs ** 2, v, 1); lim = pp[1]
            rows.append(dict(case=name, pos=pos, lam=lam, F=F, limit=float(lim), err4=float(100 * (F.get(4, np.nan) - lim) / lim)))
    return rows


def figs(A, S, W, Dm):
    cm = plt.get_cmap('viridis')
    # b2: Purcell spectra
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.3), sharey=True)
    for j, h in enumerate(HS): ax[0].semilogy(S['lambda_nm'], S[f'Fp_x_h{h}'], c=cm(j / 9), lw=1.6, label=f'{h}')
    for j, g in enumerate(GAPS):
        d, s, L, _ = Dm[g]; ax[1].semilogy(d['lambda_nm'], d[f'Fp_x_{s}'], c=cm(j / 5), lw=1.6, label=f'{g} (L={L})')
    ax[0].legend(title='h (nm)', fontsize=8.5, ncol=2); ax[1].legend(title='g (nm)', fontsize=8, ncol=2)
    for a, s in zip(ax, 'ab'): a.axvline(1550, c='0.5', ls=':', lw=1); a.set_xlabel('wavelength (nm)'); lab(a, s)
    ax[0].set_ylabel(r'$F_p=\Gamma_T/\Gamma_0$'); fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_b2_spectra.png')); plt.close(fig)
    # b3: single rod tau_ab vs h (wavelengths; lengths)
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.2))
    for lam, ls in ((1450, '-'), (1550, '--'), (1650, ':')):
        ax[0].plot(HS, [A['single_lam'][lam][h]['tau_ps'] for h in HS], ls, c=CS, lw=2, label=f'{lam} nm')
    for j, L in enumerate(sorted(A['lengths'])):
        d = full(f'S_L{L}_E_H4'); ax[1].plot(HS, [point(d, f'h{h}')['tau_ps'] for h in HS], c=cm(j / max(1, len(A['lengths']) - 1)), lw=2,
                                              label=f'L = {L} nm ({A["lengths"][L]["peak"]:.0f} nm)')
    for a, s in zip(ax, 'ab'): a.set_xlabel('h (nm)'); a.set_ylabel(r'$\tau_{ab}$ (ps)'); a.legend(fontsize=8.5); lab(a, s)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_b3_single.png')); plt.close(fig)
    # b4: single rod g2
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.2))
    tm = 5 * A['single'][40]['tau_ps']; t = np.linspace(0, tm, 1200)
    for h, ls in ((10, '-'), (20, '--'), (40, '-.')):
        g = paper_g2(t * 1e-3, gamma0(1550) * A['single'][h]['Fp'], OM); ax[0].plot(np.r_[-t[::-1], t], np.r_[g[::-1], g], ls, c=CS, lw=2, label=f'h = {h} nm')
    t2 = np.linspace(0, 5 * max(v['tau10'] for v in A['lengths'].values()), 1200)
    for j, L in enumerate(sorted(A['lengths'])):
        g = 1 - np.exp(-t2 / A['lengths'][L]['tau10']); ax[1].plot(np.r_[-t2[::-1], t2], np.r_[g[::-1], g], c=cm(j / max(1, len(A['lengths']) - 1)), lw=2, label=f'L = {L} nm')
    for a, s in zip(ax, 'ab'): a.set_xlabel(r'$\tau$ (ps)'); a.set_ylabel(r'$g^{(2)}(\tau)$'); a.set_ylim(0, 1.03); a.legend(fontsize=8.5, loc='lower right'); lab(a, s)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_b4_single_g2.png')); plt.close(fig)
    # b5: angle
    labs = ['t0', 't15', 't30', 't45', 't60', 't75', 't90', 's30', 's60', 'smid']; xt = range(len(labs))
    names = ['0', '15', '30', '45', '60', '75', '90', 'side\n30', 'side\n60', 'side\ncentre']
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.3))
    for s, al, mk in ((5, 1, 'o'), (10, 0.5, 's')):
        d = W[s]
        if d is None: continue
        for dip, c in (('x', '#9a3412'), ('y', CS), ('z', '#2a7a4b')):
            ax[0].semilogy(xt, [point(d, p, dip)['tau_ps'] for p in labs], '-' + mk, c=c, alpha=al, ms=4, lw=1.6, label=f'{dip}, s = {s} nm')
        for dip, c in (('x', '#9a3412'), ('y', CS)):
            ax[1].plot(xt, [100 * point(d, p, dip)['eta'] for p in labs], '-' + mk, c=c, alpha=al, ms=4, lw=1.6, label=f'{dip}, s = {s} nm')
    for a, s in zip(ax, 'ab'): a.set_xticks(list(xt)); a.set_xticklabels(names, fontsize=8.5); a.set_xlabel('polar angle (deg) / side position'); lab(a, s)
    ax[0].set_ylabel(r'$\tau_{ab}$ (ps)'); ax[1].set_ylabel(r'$\eta$ (%)'); ax[0].legend(fontsize=7.5, ncol=2); ax[1].legend(fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_b5_angle.png')); plt.close(fig)
    # b6/b7: dimer position in the gap (tuned dimers with P line, else the 4-wavelength L270 set)
    def pos_curve(d, g, dip, lam):
        cols = sorted({c.split('_')[-1] for c in d.dtype.names if c.startswith(f'Fp_{dip}_h')}, key=lambda s: float(s[1:]))
        hs = np.array([float(c[1:]) for c in cols]); xs = g / 2 - hs
        ta = np.array([tau_ps(at(d, f'Fp_{dip}_{c}', lam), lam) for c in cols]); o = np.argsort(xs); xs, ta = xs[o], ta[o]
        return np.r_[-xs[::-1], xs[1:]], np.r_[ta[::-1], ta[1:]]
    P = {g: Dm[g][0] for g in GAPS if Dm[g][3] == 'tuned'}
    if len(P) < 3:
        P = {g: load(os.path.join(EX, f'tri2_L270_G{g}_P_H4_M.csv')) for g in (10, 20, 40, 60)}; A['source']['position'] = 'L270 P-line, 4 wavelengths (fallback)'
    else:
        A['source']['position'] = 'tuned dimers, P line, full spectra'
    g0 = 20 if 20 in P else sorted(P)[0]
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.2)); lamset = (1480, 1550, 1660)
    for k, dip in enumerate('xz'):
        for lam, ls in zip(lamset, ('-', '--', ':')):
            X, Y = pos_curve(P[g0], g0, dip, lam); ax[k].plot(X, Y, ls, c=CS if dip == 'x' else CD, lw=2, label=f'{lam} nm')
        ax[k].set_xlabel('position from the gap centre (nm)'); ax[k].set_ylabel(r'$\tau_{ab}$ (ps)'); ax[k].legend(fontsize=9); lab(ax[k], 'ab'[k])
    A['dimer_pos'] = {dip: dict(zip(*[list(map(float, v)) for v in pos_curve(P[g0], g0, dip, 1550)])) for dip in 'xz'}; A['dimer_pos_gap'] = g0
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_b6_dimer_position.png')); plt.close(fig)
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.2))
    for k, dip in enumerate('xz'):
        for j, g in enumerate(sorted(P)):
            X, Y = pos_curve(P[g], g, dip, 1550); ax[k].plot(X, Y, c=cm(j / max(1, len(P) - 1)), lw=2, label=f'g = {g} nm')
        ax[k].set_xlabel('position from the gap centre (nm)'); ax[k].set_ylabel(r'$\tau_{ab}$ (ps)'); ax[k].legend(fontsize=8.5); lab(ax[k], 'ab'[k])
        if dip == 'x': ax[k].set_yscale('log')
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_b7_dimer_gaps.png')); plt.close(fig)
    # b8: dimer g2 x vs z at g = 40
    d, s, L, _ = Dm[40]; fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.2))
    for k, dip in enumerate('xz'):
        tm = 5 * max(tau_ps(at(d, f'Fp_{dip}_{s}', lam), lam) for lam in (1450, 1550, 1650)); t = np.linspace(0, tm, 1500)
        for lam, ls in ((1450, '-'), (1550, '--'), (1650, ':')):
            g = paper_g2(t * 1e-3, gamma0(lam) * at(d, f'Fp_{dip}_{s}', lam), OM); ax[k].plot(np.r_[-t[::-1], t], np.r_[g[::-1], g], ls, c=CS if dip == 'x' else CD, lw=2, label=f'{lam} nm')
        ax[k].set_xlabel(r'$\tau$ (ps)'); ax[k].set_ylabel(r'$g^{(2)}(\tau)$'); ax[k].set_ylim(0, 1.03); ax[k].legend(fontsize=9, loc='lower right'); lab(ax[k], 'ab'[k])
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_b8_dimer_g2.png')); plt.close(fig)
    # b9: compare single vs dimer at h = 10, 20
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.2))
    for a, h, sl in zip(ax, (10, 20), 'ab'):
        ts, td = A['single'][h]['tau_ps'], A['dimer'][2 * h]['tau_ps']; t = np.linspace(0, 5 * max(ts, td), 900)
        for tt, c, nm in ((ts, CS, 'single rod'), (td, CD, 'dimer')):
            g = 1 - np.exp(-t / tt); a.plot(np.r_[-t[::-1], t], np.r_[g[::-1], g], c=c, lw=2, label=fr'{nm}: $\tau_{{ab}}$ = {tt:.2f} ps')
        a.set_xlabel(r'$\tau$ (ps)'); a.set_ylabel(r'$g^{(2)}(\tau)$'); a.set_ylim(0, 1.03); a.legend(fontsize=9, loc='lower right'); lab(a, sl)
        a.text(0.97, 0.93, f'h = {h} nm', transform=a.transAxes, ha='right')
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_b9_compare.png')); plt.close(fig)
    # b10: pump enhancement and brightness
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.2))
    ax[0].semilogy(HS, [A['single'][h]['K2'] for h in HS], '-o', c=CS, ms=4, lw=1.8, label='single rod')
    ax[0].semilogy([g // 2 for g in GAPS], [A['dimer'][g]['K2'] for g in GAPS], '-o', c=CD, ms=4, lw=1.8, label='dimer')
    ax[1].plot(HS, [A['single'][h]['bright'] for h in HS], '-o', c=CS, ms=4, lw=1.8, label='single rod')
    ax[1].plot([g // 2 for g in GAPS], [A['dimer'][g]['bright'] for g in GAPS], '-o', c=CD, ms=4, lw=1.8, label='dimer')
    ax[0].set_ylabel(r'$|E_{loc}/E_0|^2$'); ax[1].set_ylabel(r'$\eta\times$ collected fraction (NA 0.9)')
    for a, s in zip(ax, 'ab'): a.set_xlabel('h (nm)'); a.legend(fontsize=9); lab(a, s)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_b10_bright.png')); plt.close(fig)


if __name__ == '__main__':
    main()
