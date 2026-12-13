"""First estimate (2026-12-13) of the polarization entanglement of XX-X cascade photon pairs for an emitter in the
dimer / ring-trimer antennas, from the BEM Green tensor (isi/results/pc_trimer). Time-integrated concurrence of the
ideal cascade (no dephasing, same Purcell tensor for XX and X lines, QD axes along the principal axes of the in-plane
Purcell tensor):  C = 2 gH gV / (gH + gV) / |(gH + gV)/2 + i (FSS + |dLamb|)|,  g = hbar Gamma0 * Fp (principal values),
dLamb = polarization-dependent Lamb shift (acts as extra FSS). usage: python isi/analysis/entangle_quick.py"""
import glob, numpy as np
HB = 0.6582119569; g0 = HB / 1.5                 # hbar Gamma0 (ueV) for tau0 = 1.5 ns


def read(fn):
    f = open(fn); h = f.readline(); hd = f.readline().strip().split(','); v = [float(x) for x in f.readline().split(',')]
    return h[2:].split(' | ')[0], dict(zip(hd, v))


def conc(gH, gV, d):
    G = gH + gV; return 2 * gH * gV / G / abs(G / 2 + 1j * d)


res = []
for fn in glob.glob('isi/results/pc_trimer/results/h5/*/lam_*.csv'):
    try:
        lab, c = read(fn)
    except Exception:
        continue
    for p in ('c', 'y5', 'y10'):
        Fx, Fy, Fd = c[f'Fp_x_{p}'], c[f'Fp_y_{p}'], c[f'Fp_d_{p}']; Fxy = Fd - (Fx + Fy) / 2
        w = np.linalg.eigvalsh([[Fx, Fxy], [Fxy, Fy]]); dL = -0.5 * g0 * (c[f'ReG_x_{p}'] - c[f'ReG_y_{p}'])
        res.append((lab, int(c['lambda_nm']), p, w[1], w[0], dL, [conc(w[1] * g0, w[0] * g0, s + abs(dL)) for s in (0, 10, 20, 40)]))
for lam in (1320, 1550):
    print('==', lam)
    for r in sorted([r for r in res if r[1] == lam], key=lambda r: -r[6][2])[:6]:
        print(f'  {r[0]:45s} {r[2]:4s} Fp={r[3]:.0f}/{r[4]:.0f} dLamb={r[5]:6.1f} ueV  C(FSS=0,10,20,40 ueV)=', ' '.join(f'{x:.3f}' for x in r[6]))
for F in (1, 15, 25):
    print(f'balanced dielectric cavity Fp={F}: ', ' '.join(f'{conc(F * g0, F * g0, s):.3f}' for s in (0, 10, 20, 40)))
