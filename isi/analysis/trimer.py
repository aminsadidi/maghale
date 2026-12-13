"""Analysis of the ring-trimer BEM campaign run on the supervisor's PC (isi/results/pc_trimer, December 2026).
Python port of labkit/trimer_ring/tr_metrics.m; writes isi/results/pc_trimer/summary/*.csv, trimer.json and figures
isi/figures/fig_t1..t4.  usage: python isi/analysis/trimer.py"""
import os, re, glob, json, csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, '..', 'results', 'pc_trimer'); FIG = os.path.join(HERE, '..', 'figures')
OUT = os.path.join(RES, 'summary'); os.makedirs(OUT, exist_ok=True)
TAU0, HB, GSTAR = 1.5, 0.6582119569, 10.0        # ns, ueV*ns, ueV


def read(fn):
    with open(fn) as f:
        head = f.readline(); hdr = f.readline().strip().split(','); v = [float(x) for x in f.readline().split(',')]
    return head[2:].split(' | ')[0].strip(), dict(zip(hdr, v))


def metrics(c, p='c'):
    q = lambda n, d: c.get(f'{n}_{d}_{p}', np.nan)
    F = np.array([q('Fp', d) for d in 'xyd']); T = np.array([q('T', d) for d in 'xyd'])
    Pc = np.array([q('f_zNA09', d) for d in 'xyd']) * T
    th = np.radians(np.arange(180)); c2, s2, sc = np.cos(th) ** 2, np.sin(th) ** 2, np.sin(th) * np.cos(th)
    qf = lambda Q: Q[0] * c2 + Q[1] * s2 + 2 * (Q[2] - (Q[0] + Q[1]) / 2) * sc
    Fth = qf(F); i = int(np.nanargmax(Fth)); Fb = Fth[i]; Tb = qf(T)[i]; Cb = qf(Pc)[i]
    I = lambda Fp: (Fp / TAU0) / (Fp / TAU0 + 2 * GSTAR / HB)
    return dict(Fp_x=F[0], Fp_y=F[1], Fp_z=q('Fp', 'z'), Fp=Fb, theta=i, eta=Tb / Fb, coll=Cb / Tb, eta_x=T[0] / F[0],
                coll_x=Pc[0] / T[0], tau_ps=1e3 * TAU0 / Fb, I10=I(Fb), score=Tb / Fb * Cb / Tb * I(Fb),
                K2x=c.get(f'Kxx_{p}', np.nan), dl_meV=-0.5 * HB / TAU0 * c.get(f'ReG_x_{p}', np.nan) * 1e-3)


def parse(label):
    d = dict(fam=label.split()[0])
    for k, v in re.findall(r'(\w+)=(-?[\d.]+)', label): d[k] = float(v)
    return d


rows = []
for fn in sorted(glob.glob(os.path.join(RES, 'results', 'h5', '*', 'lam_*.csv'))):
    try:
        label, c = read(fn)
    except Exception:
        continue                                      # files damaged in transfer
    key = os.path.basename(os.path.dirname(fn)); lam = int(c['lambda_nm'])
    if lam not in (1320, 1550): continue
    r = dict(key=key, label=label, band=lam, **parse(label)); r.update(metrics(c))
    for p in ('y5', 'y10'): r['Fp_' + p] = metrics(c, p)['Fp']
    rows.append(r)

# reference: the tuned dimer (arm length with the largest Fp at the band) for each R and band
ref = {}
for r in rows:
    if r['fam'] == 'dimer':
        k = (int(r['R']), r['band'])
        if k not in ref or r['Fp_x'] > ref[k]['Fp_x']: ref[k] = r
tri = [r for r in rows if r['fam'] != 'dimer' and (int(r['R']), r['band']) in ref and
       abs(r['L'] - ref[(int(r['R']), r['band'])]['L']) < 0.5]
for r in tri:
    d = ref[(int(r['R']), r['band'])]
    r['gain_Fp'] = r['Fp'] / d['Fp']; r['gain_score'] = r['score'] / d['score']; r['ref_key'] = d['key']
cols = ['key', 'label', 'fam', 'band', 'R', 'L', 'L3', 'phi', 'rtip', 'xoff', 'sgap', 'Fp', 'Fp_x', 'Fp_y', 'Fp_z', 'theta',
        'eta', 'coll', 'tau_ps', 'I10', 'score', 'K2x', 'dl_meV', 'Fp_y5', 'Fp_y10', 'gain_Fp', 'gain_score', 'ref_key']
with open(os.path.join(OUT, 'screening_h5.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, cols, extrasaction='ignore'); w.writeheader()
    for r in sorted(list(ref.values()) + tri, key=lambda r: (r['band'], -r.get('score', 0))): w.writerow(r)

# full spectra of the best geometries (mesh 4 nm)
spec = {}
for d in sorted(glob.glob(os.path.join(RES, 'results', 'h4', '*_a*'))):
    pts = []
    for fn in glob.glob(os.path.join(d, 'lam_*.csv')):
        try:
            label, c = read(fn); pts.append((c['lambda_nm'], metrics(c)))
        except Exception:
            pass
    pts.sort(key=lambda t: t[0]); spec[os.path.basename(d)] = dict(label=label, lam=[p[0] for p in pts], m=[p[1] for p in pts])

# ----- summary json
J = dict(ref={f'{k[0]}_{k[1]}': dict(key=v['key'], L=v['L'], Fp=v['Fp'], tau_ps=v['tau_ps'], eta=v['eta'], coll=v['coll'],
                                     score=v['score']) for k, v in ref.items()})
for band in (1320, 1550):
    tb = sorted([r for r in tri if r['band'] == band], key=lambda r: -r['score'])
    J[f'best_{band}'] = [{k: r.get(k) for k in cols if k in r} for r in tb[:8]]
    J[f'bestFp_{band}'] = [{k: r.get(k) for k in cols if k in r} for r in sorted(tb, key=lambda r: -r['Fp'])[:5]]
    J[f'n_{band}'] = len(tb)
    for fam in ('ring', 'shift', 'dolmen'):
        t = [r for r in tb if r['fam'] == fam]
        if t: J[f'best_{fam}_{band}'] = {k: t[0].get(k) for k in cols if k in t[0]}
J['spectra'] = {k: dict(label=v['label'], peak=v['lam'][int(np.argmax([m['Fp'] for m in v['m']]))],
                        Fp_max=max(m['Fp'] for m in v['m']), n=len(v['lam'])) for k, v in spec.items()}
# mesh check h5 vs h4 at the band for the spectra geometries
mc = []
for k in spec:
    for fn in glob.glob(os.path.join(RES, 'results', 'h5', k, 'lam_*.csv')):
        try:
            _, c5 = read(fn)
        except Exception:
            continue
        l = c5['lambda_nm']
        if l in spec[k]['lam']:
            m4 = spec[k]['m'][spec[k]['lam'].index(l)]['Fp']; m5 = metrics(c5)['Fp']
            mc.append(dict(key=k, lam=l, Fp_h5=m5, Fp_h4=m4, dev=100 * (m5 / m4 - 1)))
J['mesh'] = mc
json.dump(J, open(os.path.join(RES, 'trimer.json'), 'w'), indent=1, default=float)

# ----- figures
plt.rcParams.update({'font.size': 9})
Rs = sorted({int(r['R']) for r in tri})
fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
for j, band in enumerate((1320, 1550)):
    for R in Rs:
        t = sorted([r for r in tri if r['band'] == band and r['fam'] == 'ring' and int(r['R']) == R and r.get('rtip', 0) == 0
                    and r['L3'] == r['L']], key=lambda r: r['phi'])
        if t: ax[j].plot([r['phi'] for r in t], [r['gain_Fp'] for r in t], 'o-', ms=3, label=f'R = {R} nm')
    ax[j].axhline(1, color='k', lw=0.6, ls=':'); ax[j].set_xlabel('angle of the third rod, phi (deg)')
    ax[j].set_ylabel('Fp (trimer) / Fp (dimer)'); ax[j].set_title(f'{"ab"[j]}   {band} nm, tip on the circle', loc='left')
ax[1].legend(frameon=False); fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_t1_ring_phi.png'), dpi=200); plt.close(fig)

fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
for j, band in enumerate((1320, 1550)):
    for R in Rs:
        for sg, ls in ((10, '-'), (20, '--')):
            t = sorted([r for r in tri if r['band'] == band and r['fam'] == 'shift' and int(r['R']) == R and r.get('sgap') == sg],
                       key=lambda r: r['xoff'])
            if t: ax[j].plot([r['xoff'] for r in t], [r['gain_Fp'] for r in t], ls, marker='o', ms=3,
                             color=f'C{Rs.index(R)}', label=f'R = {R} nm, gap {sg} nm')
    ax[j].axhline(1, color='k', lw=0.6, ls=':'); ax[j].set_xlabel('lateral offset of the third rod, xoff (nm)')
    ax[j].set_ylabel('Fp (trimer) / Fp (dimer)'); ax[j].set_title(f'{"ab"[j]}   {band} nm, vertical third rod', loc='left')
ax[1].legend(frameon=False, fontsize=7); fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_t2_shift.png'), dpi=200); plt.close(fig)

fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
for k, v in spec.items():
    ax[0].plot(v['lam'], [m['Fp'] for m in v['m']], label=v['label'].replace('ring ', ''))
    ax[1].plot(v['lam'], [m['eta'] for m in v['m']])
for a, yl in zip(ax, ('Purcell factor (best in-plane dipole)', 'radiative efficiency')):
    a.set_xlabel('wavelength (nm)'); a.set_ylabel(yl)
    for b in (1320, 1550): a.axvline(b, color='k', lw=0.5, ls=':')
ax[0].legend(frameon=False, fontsize=7); ax[0].set_title('a', loc='left'); ax[1].set_title('b', loc='left')
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_t3_spectra.png'), dpi=200); plt.close(fig)
print(json.dumps({k: J[k] for k in J if k.startswith(('ref', 'n_', 'spectra', 'mesh'))}, indent=1, default=float)[:3000])
