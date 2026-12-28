"""Analysis of the entanglement follow-up run (labkit/trimer_ring, mode 'entangle', supervisor's PC; 'entci' = GitHub test).
Input: <root>/results/h<mesh>/<geometry key>/lam_<nm>.csv with 25 emitter positions (labels x..y..z..) and dipoles x, y, z, d.
For every geometry, band and position: in-plane Purcell tensor -> principal Purcell factors (the two exciton dipoles of the QD), the
polarisation-dependent Lamb shift, the out-of-plane (z, perpendicular) dipole, and the concurrence of the ideal XX-X cascade
C = 2 gH gV / (gH + gV) / |(gH + gV)/2 + i (FSS + |dLamb|)| for FSS = 0, 10, 20, 40 ueV (worst-case sign). Same for the
biexciton line (band + 2 nm) and the mesh check (4 vs 5 nm). Writes <out>/entangle_full.json and figures.
usage: python isi/analysis/entangle_full.py <root of the entangle run> [<out dir>]"""
import glob, json, os, re, sys
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
HB = 0.6582119569; G0 = HB / 1.5                     # hbar Gamma0 (ueV), tau0 = 1.5 ns
FSS = (0, 10, 20, 40)


def read(fn):
    f = open(fn); h = f.readline(); hd = f.readline().strip().split(','); v = [float(x) for x in f.readline().split(',')]
    return h[2:].split(' | ')[0], dict(zip(hd, v))


def pos_of(lab):
    m = re.match(r'x(m?[\dp]+)y(m?[\dp]+)z(m?[\dp]+)$', lab)
    return tuple(float(s.replace('m', '-').replace('p', '.')) for s in m.groups())


def conc(gH, gV, d):
    G = gH + gV; return 2 * gH * gV / G / abs(G / 2 + 1j * d)


def analyse(c, plab):
    Fx, Fy, Fd = c.get(f'Fp_x_{plab}', np.nan), c.get(f'Fp_y_{plab}', np.nan), c.get(f'Fp_d_{plab}', np.nan)
    if not np.isfinite(Fx): return None
    Fxy = Fd - (Fx + Fy) / 2
    w, v = np.linalg.eigh([[Fx, Fxy], [Fxy, Fy]])
    ang = float(np.degrees(np.arctan2(v[1, 1], v[0, 1])) % 180)
    # Lamb shift along the principal axes (same quadratic form for Re G)
    Rx, Ry, Rd = c[f'ReG_x_{plab}'], c[f'ReG_y_{plab}'], c[f'ReG_d_{plab}']; Rxy = Rd - (Rx + Ry) / 2
    q = lambda vec: Rx * vec[0] ** 2 + Ry * vec[1] ** 2 + 2 * Rxy * vec[0] * vec[1]
    dL = -0.5 * G0 * (q(v[:, 1]) - q(v[:, 0]))
    eta = c[f'T_x_{plab}'] / Fx
    return dict(F1=float(w[1]), F2=float(w[0]), axis_deg=ang, dLamb_ueV=float(dL), Fz=float(c[f'Fp_z_{plab}']), eta_x=float(eta),
                C={str(s): float(conc(w[1] * G0, w[0] * G0, s + abs(dL))) for s in FSS})


def main(root, out):
    os.makedirs(out, exist_ok=True)
    R = {}
    for fn in sorted(glob.glob(os.path.join(root, 'results', 'h*', '*', 'lam_*.csv'))):
        try:
            lab, c = read(fn)
        except Exception as e:
            print('unreadable', fn, e); continue
        h = os.path.basename(os.path.dirname(os.path.dirname(fn)))[1:]; key = os.path.basename(os.path.dirname(fn)); lam = int(c['lambda_nm'])
        plabs = sorted({k[len('Fp_x_'):] for k in c if k.startswith('Fp_x_')})
        res = {}
        for p in plabs:
            a = analyse(c, p)
            if a: res[p] = dict(pos=pos_of(p), **a)
        R.setdefault(key, dict(label=lab, data={}))['data'].setdefault(h, {})[lam] = res
    summary = {}
    for key, g in R.items():
        for h, byl in g['data'].items():
            for lam, res in byl.items():
                if not res: continue
                best = max(res.items(), key=lambda kv: kv[1]['C']['20'])
                ctr = res.get('x0y0z0')
                summary[f'{key}|h{h}|{lam}'] = dict(label=g['label'], n_pos=len(res), best_pos=best[1]['pos'], best=best[1], centre=ctr,
                                                    good_positions_C20_gt_0p9=[v['pos'] for v in res.values() if v['C']['20'] > 0.9])
                print(f"{g['label']:42s} h{h} {lam}: {len(res)} positions; best at {best[1]['pos']} Fp {best[1]['F1']:.0f}/{best[1]['F2']:.0f} "
                      f"dLamb {best[1]['dLamb_ueV']:+.1f} ueV Fz {best[1]['Fz']:.1f}  C(0,10,20,40) " + ' '.join(f"{best[1]['C'][str(s)]:.3f}" for s in FSS)
                      + f"   | {len(summary[f'{key}|h{h}|{lam}']['good_positions_C20_gt_0p9'])} positions with C(20 ueV) > 0.9")
    json.dump(dict(summary=summary, all={k: {h: {str(l): r for l, r in byl.items()} for h, byl in g['data'].items()} for k, g in R.items()},
                   labels={k: g['label'] for k, g in R.items()}), open(os.path.join(out, 'entangle_full.json'), 'w'), indent=1, default=float)
    # figure: concurrence (FSS 20 ueV) and the perpendicular dipole along the three lines through (0, 5, 0) for each trimer at its band
    for key, g in R.items():
        if 'dimer' in key: continue
        for h, byl in g['data'].items():
            for lam, res in byl.items():
                if len(res) < 10: continue
                fig, ax = plt.subplots(1, 3, figsize=(13, 3.6))
                lines = (('y (x = 0, z = 0)', lambda p: p[0] == 0 and p[2] == 0, 1), ('x (y = 5, z = 0)', lambda p: p[1] == 5 and p[2] == 0, 0),
                         ('z (x = 0, y = 5)', lambda p: p[0] == 0 and p[1] == 5, 2))
                for j, (axis, sel, idx) in enumerate(lines):
                    pts = sorted([v for v in res.values() if sel(v['pos'])], key=lambda v: v['pos'][idx])
                    s = [v['pos'][idx] for v in pts]
                    ax[j].plot(s, [v['C']['20'] for v in pts], 'o-', c='#2a7a4b', label='concurrence, FSS 20 ueV')
                    ax[j].plot(s, [v['C']['0'] for v in pts], 's--', c='#7cc49a', ms=4, label='concurrence, FSS 0')
                    a2 = ax[j].twinx(); a2.plot(s, [v['F2'] / v['F1'] for v in pts], '^:', c='#1f4e9c', ms=4, label='Fp weak / strong')
                    a2.set_ylim(0, 1.05); a2.set_ylabel('Fp weak / strong', color='#1f4e9c')
                    ax[j].set_ylim(0, 1.05); ax[j].set_xlabel(f'emitter position along {axis} (nm)'); ax[j].set_ylabel('concurrence')
                    if j == 0: ax[j].legend(fontsize=7, loc='lower left')
                fig.suptitle(f"{g['label']}, mesh {h} nm, {lam} nm", fontsize=10); fig.tight_layout()
                fig.savefig(os.path.join(out, f'entangle_lines_{key}_h{h}_{lam}.png'), dpi=150); plt.close(fig)


if __name__ == '__main__':
    root = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'entangle')
    main(root, out)
