"""Nanorod antennas in the style of Bagheri Harouni & Rafieian Najaf Abadi, Plasmonics 12, 1 (2017):
two-level emitter, CW weak Rabi driving, Dung-Knoell-Welsch quantization, total decay rate from the Green function,
    Gamma_T = (2 d^2 / hbar eps0) n.Im G(r,r;w).n / ...  ==  Gamma0 * Fp,     Fp = 1 + ImG_s   (BEM, job_tri2)
    A = 2 Om+ Om- Gamma_T / (Delta^2 + (Gamma_T/2)^2)                         (paper Eq. 10)
    g2(tau) = 1 - exp(-(A + Gamma_T) tau),  tau_ab = 1 / (A + Gamma_T)        (paper Eqs. 12-13, adiabatic coherence)
and, as a check of the adiabatic step, the exact solution of the same master equation (optical Bloch equations,
quantum regression: g2(tau) = rho_ee(tau | rho(0) = |g><g|) / rho_ee(inf)), with optional pure dephasing gamma*.
Also: pulsed pi-pulse excitation (g2(0) and indistinguishability vs pulse length), detector-jitter convolution,
dipole orientation x / y / z, emission wavelength, rod length.
usage: python isi/analysis/paper_style.py -> isi/results/paper_style.json, isi/figures/fig_p*.png"""
import os, re, glob, json, sys
import numpy as np, matplotlib
from scipy.linalg import expm
matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from dist_study import series, HS, GAPS  # noqa: E402
RES = os.path.join(HERE, '..', 'results'); FIG = os.path.join(HERE, '..', 'figures'); EX = os.path.join(RES, 'bem_extra')
plt.rcParams.update({'font.size': 10.5, 'savefig.bbox': 'tight', 'savefig.dpi': 170, 'axes.grid': True, 'grid.alpha': 0.3})
HB = 0.6582119569          # hbar in ueV*ns  (= meV*ps)
TAU0 = 1.5                 # free-space lifetime at 1550 nm (ns)
COL = dict(single='#1f4e9c', dimer='#b8892a', trimer='#9a3412')
LAB = dict(single='single rod', dimer='dimer (gap centre)', trimer='trimer (gap centre)')


def gamma0(lam):           # 1/ns
    return (1.0 / TAU0) * (1550.0 / lam) ** 3


# ---------------------------------------------------------------- Green-function input
def load_all():
    """Fp, ReG (x, y, z dipoles) vs wavelength for every structure / distance; key (kind, h)"""
    D = {}
    d = series('S_L275_E_H4')
    for h in HS: D[('single', h)] = (d, f'h{h}')
    for kind, fmt in (('dimer', 'L275_G{g}_H4'), ('trimer', 'L275_R295_A0_Y160_G{g}_H4')):
        for g in GAPS:
            stem = 'L275_R295_A0_Y160_H4' if (kind == 'trimer' and g == 40) else fmt.format(g=g)
            s = series(stem)
            if s is not None: D[(kind, g // 2)] = (s, 'c')
    return D


def rates(D, key, dip='x', lam=1550.0):
    d, s = D[key]; L = d['lambda_nm']
    Fp = float(np.interp(lam, L, d[f'Fp_{dip}_{s}'])); ReG = float(np.interp(lam, L, d[f'ReG_{dip}_{s}']))
    eta = float(np.interp(lam, L, d[f'T_{dip}_{s}'] / d[f'Fp_{dip}_{s}']))
    G0 = gamma0(lam)
    return dict(Fp=Fp, GT=G0 * Fp, delta=-0.5 * G0 * ReG, eta=eta)     # 1/ns


# ---------------------------------------------------------------- paper (adiabatic) formulas
def paper_tau_ab(GT, Om, Delta=0.0):
    A = 2 * Om * Om * GT / (Delta ** 2 + (GT / 2) ** 2)
    return 1.0 / (A + GT), A


def paper_g2(tau, GT, Om, Delta=0.0):
    t_ab, _ = paper_tau_ab(GT, Om, Delta); return 1 - np.exp(-tau / t_ab)


# ---------------------------------------------------------------- exact master equation (same Hamiltonian, Markov)
# rho as vector [rho_gg, rho_ee, rho_eg, rho_ge];  H = -Delta s+s- + (Om/2)(s+ + s-)  (rotating frame, Om real = 2 Om+)
def liouv(GT, Om, Delta=0.0, gd=0.0):
    G2 = GT / 2 + gd
    Lm = np.zeros((4, 4), complex)
    # d rho_ee = -GT rho_ee - i Om/2 (rho_ge - rho_eg)
    Lm[1, 1] = -GT; Lm[1, 3] += -0.5j * Om; Lm[1, 2] += 0.5j * Om
    Lm[0, 1] = GT;  Lm[0, 3] += 0.5j * Om;  Lm[0, 2] += -0.5j * Om
    # d rho_eg = (i Delta - G2) rho_eg - i Om/2 (rho_gg - rho_ee)
    Lm[2, 2] = 1j * Delta - G2; Lm[2, 0] += -0.5j * Om; Lm[2, 1] += 0.5j * Om
    Lm[3, 3] = -1j * Delta - G2; Lm[3, 0] += 0.5j * Om; Lm[3, 1] += -0.5j * Om
    return Lm


def exact_g2(tau, GT, Om, Delta=0.0, gd=0.0):
    Lm = liouv(GT, Om, Delta, gd)
    w, V = np.linalg.eig(Lm); Vi = np.linalg.inv(V); x0 = np.array([1, 0, 0, 0], complex)
    c = Vi @ x0
    ree = np.real((V[1, :] * c) @ np.exp(np.outer(w, tau)))
    k = np.argmin(abs(w)); ss = np.real(V[1, k] * c[k])
    return ree / ss


def width(tau, g):
    """antibunching time: tau where g2 reaches 1 - 1/e (same definition as the paper for its exponential)"""
    i = np.argmax(g >= 1 - np.exp(-1))
    return float(np.interp(1 - np.exp(-1), g[i - 1:i + 1], tau[i - 1:i + 1])) if i > 0 else np.nan


def jitter(tau, g, fwhm):
    """convolution of g2(tau) (symmetric) with a Gaussian detector response of the given FWHM (two detectors: sqrt2 x single)"""
    if fwhm <= 0: return g
    t = np.concatenate([-tau[::-1], tau[1:]]); gg = np.concatenate([g[::-1], g[1:]])
    s = fwhm / 2.3548; dt = t[1] - t[0]; k = np.arange(-int(5 * s / dt) - 1, int(5 * s / dt) + 2) * dt
    ker = np.exp(-k ** 2 / (2 * s * s)); ker /= ker.sum()
    pad = len(k) // 2; ge = np.concatenate([np.ones(pad), gg, np.ones(pad)])
    out = np.convolve(ge, ker, mode='same')[pad:-pad]
    return out[len(tau) - 1:]


# ---------------------------------------------------------------- pulsed excitation (pi pulse), g2(0) and indistinguishability
def pulsed(GT, fwhm_ps, gd=0.0):
    """resonant Gaussian pi pulse (intensity FWHM fwhm_ps) on a TLS with decay GT (1/ns) and pure dephasing gd (1/ns).
    returns N (photons per pulse), g2(0) = 2 int int_{t'>t} G2 / N^2 and I = 2 int int_{t'>t} |G1|^2 / N^2 (emitter operator, quantum regression)"""
    G = GT * 1e-3; sig = fwhm_ps / (2 * np.sqrt(2 * np.log(2))) * np.sqrt(2)      # 1/ps; field-envelope sigma (intensity sigma * sqrt2)
    t1 = np.linspace(-4 * sig, 4 * sig, 97)
    dt2 = min(1.0 / (40 * G), sig / 4); t2 = np.arange(4 * sig + dt2, 4 * sig + 14.0 / G, dt2)
    t = np.r_[t1, t2]; dts = np.diff(t); n = len(t)
    Om = np.pi / (np.sqrt(2 * np.pi) * sig) * np.exp(-(0.5 * (t[:-1] + t[1:])) ** 2 / (2 * sig ** 2))   # area pi
    U = [expm(liouv(G, o, 0.0, gd * 1e-3) * d) for o, d in zip(Om, dts)]
    x = np.zeros((n, 4), complex); x[0] = [1, 0, 0, 0]
    for k in range(n - 1): x[k + 1] = U[k] @ x[k]
    w = np.r_[dts, dts[-1]]
    ree = x[:, 1].real; N = G * np.sum(ree * w)
    S2 = np.zeros((n, 4), complex); S1 = np.zeros((n, 4), complex); G2s = 0.0; G1s = 0.0
    for k in range(n - 1):
        S2[k] = [x[k, 1], 0, 0, 0]                 # sigma- rho sigma+ = rho_ee |g><g|
        S1[k] = [x[k, 2], 0, 0, x[k, 1]]           # sigma- rho = rho_eg |g><g| + rho_ee |g><e|
        S2[:k + 1] = S2[:k + 1] @ U[k].T; S1[:k + 1] = S1[:k + 1] @ U[k].T
        G2s += np.sum(S2[:k + 1, 1].real * w[:k + 1]) * w[k + 1]            # Tr[s+ s- X] = X_ee
        G1s += np.sum(np.abs(S1[:k + 1, 3]) ** 2 * w[:k + 1]) * w[k + 1]    # Tr[s+ X] = X_ge
    G2s *= G * G; G1s *= G * G
    return dict(N=float(N), g20=float(2 * G2s / N ** 2), I=float(2 * G1s / N ** 2))


def main():
    D = load_all(); out = dict(params=dict(tau0_ns=TAU0, lam_e=1550, Om_over_G0=0.1, note='Om = Om_inc (paper convention, no near-field enhancement)'))
    Om = 0.1 * gamma0(1550.0)
    kinds = ('single', 'dimer', 'trimer')
    keys = {k: sorted(h for (kk, h) in D if kk == k) for k in kinds}

    # --- table: tau_ab per structure / distance / orientation
    tab = {}
    for (k, h) in D:
        for dip in 'xyz':
            r = rates(D, (k, h), dip); t_ab, A = paper_tau_ab(r['GT'], Om)
            tab[f'{k}|{h}|{dip}'] = dict(Fp=r['Fp'], tau_ab_ps=1e3 * t_ab, A_over_GT=A / r['GT'], eta=r['eta'], hdelta_ueV=HB * r['delta'])
    out['tau_ab'] = tab

    # --- Fig p1: tau_ab vs distance (paper Fig. 2a style: three emission wavelengths), x dipole
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.4), sharey=True)
    for a, k in zip(ax, kinds):
        for lam, ls in ((1450, ':'), (1550, '-'), (1650, '--')):
            ys = [1e3 * paper_tau_ab(rates(D, (k, h), 'x', lam)['GT'], Om)[0] for h in keys[k]]
            a.semilogy(keys[k], ys, ls, marker='o', ms=4, c=COL[k], lw=2, label=f'lambda_e = {lam} nm')
        a.axhline(1e3 * TAU0, c='0.5', lw=1); a.text(keys[k][-1], 1e3 * TAU0 * 0.6, 'free emitter (1.5 ns)', ha='right', fontsize=8.5, color='0.4')
        a.set_title(f'({"abc"[kinds.index(k)]}) {LAB[k]}', fontsize=11); a.set_xlabel('emitter - tip distance h (nm)' + ('' if k == 'single' else ',  h = g/2')); a.legend(fontsize=8.5)
    ax[0].set_ylabel('antibunching time tau_ab (ps)')
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_p1_tauab_distance.png')); plt.close(fig)

    # --- Fig p2: g2(tau) curves (paper Fig. 3a style), x dipole, 1550 nm
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
    sel = dict(single=[4, 10, 20, 40], dimer=[5, 10, 20, 40], trimer=[5, 10, 20, 40])
    cm = plt.get_cmap('viridis')
    for a, k in zip(ax, kinds):
        tmax = 0
        for j, h in enumerate(sel[k]):
            GT = rates(D, (k, h))['GT']; tmax = max(tmax, 5e3 / GT)
        tau = np.linspace(0, tmax, 600)
        for j, h in enumerate(sel[k]):
            GT = rates(D, (k, h))['GT']; g = paper_g2(tau * 1e-3, GT, Om)
            c = cm(j / (len(sel[k]) - 1)); a.plot(np.r_[-tau[::-1], tau], np.r_[g[::-1], g], c=c, lw=2, label=f'h = {h} nm' + ('' if k == 'single' else f' (g = {2*h})'))
        a.set_xlabel('delay tau (ps)'); a.set_title(f'({"abc"[kinds.index(k)]}) {LAB[k]}', fontsize=11); a.legend(fontsize=8.5); a.set_ylim(0, 1.05)
    ax[0].set_ylabel('g2(tau)  (CW, weak driving)')
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_p2_g2tau.png')); plt.close(fig)

    # --- Fig p3: dipole orientation (paper Figs. 4-5): tau_ab vs distance for x, y, z
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.4), sharey=True)
    for a, k in zip(ax, kinds):
        for dip, ls, lab in (('x', '-', 'x (along the rod axis)'), ('y', '--', 'y (in plane, perpendicular)'), ('z', ':', 'z (out of plane, perpendicular)')):
            ys = [tab[f'{k}|{h}|{dip}']['tau_ab_ps'] for h in keys[k]]
            a.semilogy(keys[k], ys, ls, marker='o', ms=4, c=COL[k], lw=2, label=lab)
        a.axhline(1e3 * TAU0, c='0.5', lw=1)
        a.set_title(f'({"abc"[kinds.index(k)]}) {LAB[k]}', fontsize=11); a.set_xlabel('emitter - tip distance h (nm)'); a.legend(fontsize=8.5)
    ax[0].set_ylabel('antibunching time tau_ab (ps)')
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_p3_orientation.png')); plt.close(fig)

    # --- Fig p4: comparison of the three structures (paper Fig. 9 style) at the same distance
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
    for a, h, hs in zip(ax, (10, 20), (10, 20)):
        GTs = {k: rates(D, (k, h))['GT'] for k in kinds}
        tau = np.linspace(0, 5e3 / min(GTs.values()), 800)
        for k in kinds:
            g = paper_g2(tau * 1e-3, GTs[k], Om); a.plot(np.r_[-tau[::-1], tau], np.r_[g[::-1], g], c=COL[k], lw=2.2, label=f'{LAB[k]}: tau_ab = {1e3/GTs[k]:.2f} ps')
        a.set_title(f'({"ab"[(10, 20).index(h)]}) emitter at h = {h} nm from the tip(s), x dipole, 1550 nm', fontsize=10.5); a.set_xlabel('delay tau (ps)'); a.legend(fontsize=9); a.set_ylim(0, 1.05)
    ax[0].set_ylabel('g2(tau)')
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_p4_compare.png')); plt.close(fig)

    # --- Fig p5: validity of the adiabatic (paper) formula and detector jitter
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.3))
    GT = rates(D, ('single', 10))['GT']; tau = np.linspace(0, 6e3 / GT, 1500)          # ps
    gP = paper_g2(tau * 1e-3, GT, Om); ax[0].plot(tau, gP, 'k-', lw=2.2, label='analytic weak-Rabi solution (Eq. 6)')
    for gd_ueV, ls in ((0, '--'), (10, '-.'), (100, ':')):
        gE = exact_g2(tau * 1e-3, GT, Om, 0.0, gd_ueV / HB); ax[0].plot(tau, gE, ls, lw=2, label=f'full master equation, hbar gamma* = {gd_ueV} ueV')
    ax[0].set_title(f'(a) single rod, h = 10 nm (hbar Gamma_T = {HB*GT:.0f} ueV)', fontsize=10.5); ax[0].set_xlabel('delay tau (ps)'); ax[0].set_ylabel('g2(tau)'); ax[0].legend(fontsize=8.5)
    # ratio of exact width to paper width vs gamma*/Gamma
    rr = np.logspace(-2, 2, 40); wr = []
    for r in rr:
        tt = np.linspace(0, 20, 4000); wr.append(width(tt, exact_g2(tt, 1.0, 0.1, 0.0, r)) / width(tt, paper_g2(tt, 1.0, 0.1)))
    ax[1].semilogx(rr, wr, 'k-', lw=2); ax[1].axhline(1, c='0.5', lw=1)
    ax[1].set_xlabel('gamma* / Gamma_T'); ax[1].set_ylabel('tau_ab(full) / tau_ab(Eq. 6)'); ax[1].set_title('(b) full solution / analytic solution', fontsize=10.5)
    # jitter: measured g2(0) vs structure for detector FWHM 20, 50 ps
    for fw, mk in ((20, 'o'), (50, 's')):
        for k in kinds:
            vals = []
            for h in keys[k]:
                GTk = rates(D, (k, h))['GT']; tt = np.linspace(0, max(10 * fw, 8e3 / GTk), 6000)
                vals.append(jitter(tt, exact_g2(tt * 1e-3, GTk, Om), fw)[0])
            ax[2].semilogy(keys[k], vals, '-' + mk, c=COL[k], ms=4, lw=1.6, label=f'{k}, jitter {fw} ps')
    ax[2].set_xlabel('emitter - tip distance h (nm)'); ax[2].set_ylabel('measured g2(0) (CW, with detector jitter)'); ax[2].legend(fontsize=7.5, ncol=2)
    ax[2].set_title('(c) what a real HBT set-up would record', fontsize=10.5)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_p5_validity.png')); plt.close(fig)
    out['adiabatic_ratio'] = dict(gamma_over_G=list(map(float, rr)), ratio=list(map(float, wr)))

    # --- Fig p6: pulsed excitation: g2(0), I vs pulse length (non-physical/control parameter)
    cases = [('single', 10), ('dimer', 20), ('dimer', 10), ('trimer', 20)]
    fws = [20, 50, 100, 200, 400, 800, 1600]
    pul = {}
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.3))
    for k, h in cases:
        GT = rates(D, (k, h))['GT']; res = [pulsed(GT, fw * 1e-3, gd=1.0 / HB) for fw in fws]
        pul[f'{k}|{h}'] = dict(fwhm_ps=fws, g20=[r['g20'] for r in res], I=[r['I'] for r in res], N=[r['N'] for r in res], tau_ps=1e3 / GT)
        lab = f'{LAB[k].split(" (")[0]}, h = {h} nm (tau = {1e3/GT:.1f} ps)'
        ax[0].loglog(fws, [r['g20'] for r in res], '-o', c=COL[k], ms=4, lw=1.8, alpha=1 if h != 10 or k == 'single' else 0.6, label=lab)
        ax[1].semilogx(fws, [r['I'] for r in res], '-o', c=COL[k], ms=4, lw=1.8, alpha=1 if h != 10 or k == 'single' else 0.6, label=lab)
    ax[0].set_xlabel('pulse length (intensity FWHM, fs)'); ax[0].set_ylabel('g2(0) per pulse'); ax[0].legend(fontsize=8.5); ax[0].set_title('(a) multi-photon probability vs pulse length (pi pulse)', fontsize=10.5)
    ax[1].set_xlabel('pulse length (intensity FWHM, fs)'); ax[1].set_ylabel('indistinguishability I'); ax[1].set_title('(b) indistinguishability (hbar gamma* = 1 ueV)', fontsize=10.5)
    for a in ax: a.axvline(200, c='0.5', ls=':', lw=1)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_p6_pulse.png')); plt.close(fig)
    out['pulsed'] = pul

    json.dump(out, open(os.path.join(RES, 'paper_style.json'), 'w'), indent=1)
    for k in kinds:
        print(k, [(h, round(tab[f'{k}|{h}|x']['tau_ab_ps'], 2), round(tab[f'{k}|{h}|y']['tau_ab_ps'], 1), round(tab[f'{k}|{h}|z']['tau_ab_ps'], 1)) for h in keys[k]])
    for c, v in pul.items(): print(c, 'tau', round(v['tau_ps'], 2), 'g20', [round(x, 4) for x in v['g20']], 'I', [round(x, 3) for x in v['I']], 'N', [round(x, 3) for x in v['N']])


if __name__ == '__main__':
    main()
