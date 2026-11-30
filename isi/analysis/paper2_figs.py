"""Figures of the article "single rod and dimer" (no trimer): geometry, Purcell spectra, comparison, validity of the
weak-driving solution, pulsed excitation, excitation/brightness. Uses the same data and functions as the report.
usage: python isi/analysis/paper2_figs.py -> isi/figures/fig_a*.png"""
import os, sys
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from dist_study import series, HS, GAPS  # noqa: E402
from paper_style import gamma0, paper_g2, exact_g2, width, jitter, pulsed, TAU0, HB, load_all, rates  # noqa: E402
from paper_figs import tab_at  # noqa: E402
from qmodel import na_fraction_dipole  # noqa: E402
import geom_study as gs  # noqa: E402
FIG = os.path.join(HERE, '..', 'figures')
plt.rcParams.update({'font.family': 'serif', 'font.size': 11, 'savefig.bbox': 'tight', 'savefig.dpi': 220,
                     'xtick.direction': 'in', 'ytick.direction': 'in', 'xtick.top': True, 'ytick.right': True, 'legend.frameon': False})
OM = 0.1 * gamma0(1550.0)
CS, CD = '#1f3b8f', '#b8892a'


def lab(a, s):
    a.text(0.03, 0.93, s, transform=a.transAxes, fontsize=15, fontweight='bold')


def geometry():
    L, D, tip = gs.L, gs.D, -20
    fig, ax = plt.subplots(2, 1, figsize=(10, 6.6), gridspec_kw=dict(height_ratios=[1, 1.05]))
    a = ax[0]; xc = tip - L / 2
    gs.rod(a, xc, 0, L, **gs.GOLD)
    for h in HS: a.plot(tip + h, 0, 'o', c=CS, ms=3.2)
    gs.emitter(a, tip + 20, 0, s=0.6)
    gs.dim(a, tip, -48, tip + 40, -48, 'h = 4 - 40 nm', (0, -14)); gs.dim(a, xc - L / 2, 50, xc + L / 2, 50, 'L', (0, 13))
    gs.dim(a, xc - L / 2 - 14, -30, xc - L / 2 - 14, 30, 'D = 60 nm', (-14, 0), rotation=90)
    a.set_ylim(-95, 75)
    a = ax[1]; g = 40; x1 = g / 2 + L / 2
    gs.rod(a, -x1, 0, L, **gs.GOLD); gs.rod(a, x1, 0, L, **gs.GOLD)
    for gg in GAPS:
        for sgn in (-1, 1): a.plot([sgn * gg / 2] * 2, [-D / 2 - 6, -D / 2 - 14], c='0.35', lw=1)
    gs.emitter(a, 0, 0); gs.dim(a, -g / 2, 44, g / 2, 44, 'g', (0, 12)); gs.dim(a, -x1 - L / 2, -60, -x1 + L / 2, -60, 'L', (0, -12))
    a.annotate('', xy=(gs.L / 2 + 40, -90), xytext=(gs.L / 2 - 10, -90), arrowprops=dict(arrowstyle='->', color='0.3')); a.text(gs.L / 2 + 46, -90, 'x', va='center')
    a.set_ylim(-105, 75)
    X1 = 20 + L / 2
    for a, s in zip(ax, 'ab'):
        a.set_xlim(-X1 - L / 2 - 45, X1 + L / 2 + 75); a.set_aspect('equal'); a.axis('off'); a.text(-X1 - L / 2 - 40, 55, s, fontsize=16, fontweight='bold')
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_a1_geometry.png')); plt.close(fig)


def spectra():
    S = series('S_L275_E_H4')
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.3), sharey=True); cm = plt.get_cmap('viridis')
    for j, h in enumerate(HS):
        ax[0].semilogy(S['lambda_nm'], S[f'Fp_x_h{h}'], c=cm(j / 9), lw=1.6, label=f'{h}')
    for j, g in enumerate(GAPS):
        d = series(f'L275_G{g}_H4'); ax[1].semilogy(d['lambda_nm'], d['Fp_x_c'], c=cm(j / 5), lw=1.6, label=f'{g}')
    ax[0].legend(title='h (nm)', fontsize=8.5, ncol=2); ax[1].legend(title='g (nm)', fontsize=8.5, ncol=2)
    for a, s in zip(ax, 'ab'): a.axvline(1550, c='0.5', ls=':', lw=1); a.set_xlabel('wavelength (nm)'); lab(a, s)
    ax[0].set_ylabel(r'$F_p = \Gamma_T/\Gamma_0$')
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_a2_spectra.png')); plt.close(fig)


def compare(D):
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.2))
    for a, h, s in zip(ax, (10, 20), 'ab'):
        GTs = {k: rates(D, (k, h))['GT'] for k in ('single', 'dimer')}
        t = np.linspace(0, 5e3 / min(GTs.values()), 900)
        for k, c, nm in (('single', CS, 'single rod'), ('dimer', CD, 'dimer')):
            g = paper_g2(t * 1e-3, GTs[k], OM)
            a.plot(np.r_[-t[::-1], t], np.r_[g[::-1], g], c=c, lw=2, label=fr'{nm}: $\tau_{{ab}}$ = {1e3 / GTs[k]:.2f} ps')
        a.set_xlabel(r'$\tau$ (ps)'); a.set_ylabel(r'$g^{(2)}(\tau)$'); a.set_ylim(0, 1.03); a.legend(fontsize=9, loc='lower right'); lab(a, s)
        a.text(0.97, 0.93, f'h = {h} nm', transform=a.transAxes, ha='right')
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_a6_compare.png')); plt.close(fig)


def validity(D):
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
    GT = rates(D, ('single', 10))['GT']; t = np.linspace(0, 6e3 / GT, 1500)
    ax[0].plot(t, paper_g2(t * 1e-3, GT, OM), 'k-', lw=2, label='Eq. (8)')
    for gd, ls in ((0, '--'), (10, '-.'), (100, ':')):
        ax[0].plot(t, exact_g2(t * 1e-3, GT, OM, 0.0, gd / HB), ls, lw=1.8, label=fr'full, $\hbar\gamma^*$ = {gd} $\mu$eV')
    ax[0].set_xlabel(r'$\tau$ (ps)'); ax[0].set_ylabel(r'$g^{(2)}(\tau)$'); ax[0].legend(fontsize=8.5, loc='lower right')
    rr = np.logspace(-2, 2, 40); wr = []
    for r in rr:
        tt = np.linspace(0, 20, 4000); wr.append(width(tt, exact_g2(tt, 1.0, 0.1, 0.0, r)) / width(tt, paper_g2(tt, 1.0, 0.1)))
    ax[1].semilogx(rr, wr, 'k-', lw=2); ax[1].axhline(1, c='0.5', lw=1)
    ax[1].set_xlabel(r'$\gamma^*/\Gamma_T$'); ax[1].set_ylabel(r'$\tau_{ab}$ (full) / $\tau_{ab}$ (Eq. 8)')
    for fw, mk in ((20, 'o'), (50, 's')):
        for k, c in (('single', CS), ('dimer', CD)):
            hs = sorted(h for (kk, h) in D if kk == k); vals = []
            for h in hs:
                G = rates(D, (k, h))['GT']; tt = np.linspace(0, max(10 * fw, 8e3 / G), 6000)
                vals.append(jitter(tt, exact_g2(tt * 1e-3, G, OM), fw)[0])
            ax[2].semilogy(hs, vals, '-' + mk, c=c, ms=4, lw=1.5, label=f'{k}, {fw} ps')
    ax[2].set_xlabel('h (nm)'); ax[2].set_ylabel(r'recorded $g^{(2)}(0)$'); ax[2].legend(fontsize=8.5, ncol=2)
    for a, s in zip(ax, 'abc'): lab(a, s)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_a9_validity.png')); plt.close(fig)


def pulse(D):
    fws = [20, 50, 100, 200, 400, 800, 1600]
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.2)); out = {}
    for (k, h), c, ls in ((('single', 10), CS, '-'), (('dimer', 20), CD, '-'), (('dimer', 10), CD, '--')):
        GT = rates(D, (k, h))['GT']; res = [pulsed(GT, f * 1e-3, gd=1.0 / HB) for f in fws]; out[(k, h)] = res
        lb = f'{"single rod" if k == "single" else "dimer"}, h = {h} nm ($\\tau$ = {1e3 / GT:.1f} ps)'
        ax[0].loglog(fws, [r['g20'] for r in res], ls + 'o', c=c, ms=4, lw=1.6, label=lb)
        ax[1].semilogx(fws, [r['I'] for r in res], ls + 'o', c=c, ms=4, lw=1.6, label=lb)
    ax[0].set_ylabel(r'$g^{(2)}(0)$ per pulse'); ax[1].set_ylabel('indistinguishability')
    for a, s in zip(ax, 'ab'): a.set_xlabel('pulse length (fs)'); a.axvline(200, c='0.5', ls=':', lw=1); lab(a, s)
    ax[0].legend(fontsize=8.5)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_a10_pulse.png')); plt.close(fig)
    return out


def bright():
    f0 = na_fraction_dipole(0.9); S = series('S_L275_E_H4')
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.2))
    sets = [('single rod', [S] * len(HS), [f'h{h}' for h in HS], HS, CS),
            ('dimer', [series(f'L275_G{g}_H4') for g in GAPS], ['c'] * 6, [g // 2 for g in GAPS], CD)]
    for nm, ds, labs, hs, c in sets:
        k2 = [tab_at(d, f'T_x_{s}', 1550) * tab_at(d, f'f_zNA0.9_x_{s}', 1550) / f0 for d, s in zip(ds, labs)]
        Fp = [tab_at(d, f'Fp_x_{s}', 1550) for d, s in zip(ds, labs)]; eta = [tab_at(d, f'T_x_{s}', 1550) / F for d, s, F in zip(ds, labs, Fp)]
        fz = [tab_at(d, f'f_zNA0.9_x_{s}', 1550) for d, s in zip(ds, labs)]
        ax[0].semilogy(hs, k2, '-o', c=c, ms=4, lw=1.8, label=nm)
        ax[1].plot(hs, [e * f for e, f in zip(eta, fz)], '-o', c=c, ms=4, lw=1.8, label=nm)
    ax[0].set_ylabel(r'$|E_{loc}/E_0|^2$ (reciprocity)'); ax[1].set_ylabel(r'$\eta\times$ collected fraction (NA 0.9)')
    for a, s in zip(ax, 'ab'): a.set_xlabel('h (nm)'); a.legend(fontsize=9); lab(a, s)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_a11_bright.png')); plt.close(fig)


if __name__ == '__main__':
    D = load_all()
    geometry(); spectra(); compare(D); validity(D); bright()
    out = pulse(D)
    for k, v in out.items(): print(k, [round(r['g20'], 4) for r in v], [round(r['I'], 3) for r in v])
