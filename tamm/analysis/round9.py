"""Round 9 (after the comments of G. M. Paterno and A. Rossini): full 3D device with the SEM-thickness porous DBR (110 / 90 nm, 44 / 38 %
pores), pore filling of the top layers under the silver, amorphised silver, thinning, dried-PBS residue, combinations; Ag-on-glass
controls. Realisation-mean spectra (seeds 1, 2) and paired per-seed changes vs the as-deposited device with the same DBR.
usage: python tamm/analysis/round9.py  -> tamm/results/round9.json, tamm/figures/fig_r9_*.png"""
import json, os, sys
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); sys.path.insert(0, HERE)
import device3d_full as D, mechanisms3d as M  # noqa: E402
plt.rcParams.update({'font.size': 10.5, 'axes.linewidth': 0.9, 'xtick.direction': 'in', 'ytick.direction': 'in', 'legend.frameon': False,
                     'savefig.bbox': 'tight', 'savefig.dpi': 200, 'axes.grid': True, 'grid.color': '#ecebe6'})
lam = D.lam
TAGS = [('base', 'as deposited (SEM DBR)', 'k'),
        ('fT50agcl', 'pores of top TiO2: 50 % AgCl', '#7cc49a'), ('fT100agcl', 'pores of top TiO2: 100 % AgCl', '#2a7a4b'),
        ('fTS100agcl', 'pores of top TiO2 + SiO2: AgCl', '#0f5132'), ('fT100salt', 'pores of top TiO2: dried salt n 1.5', '#b8892a'),
        ('f2pw', 'pores of top 2 pairs: water', '#5aa9e6'),
        ('amo1', 'amorphised Ag (wp x0.9, +0.3 eV)', '#9a3412'), ('amo2', 'amorphised Ag (wp x0.8, +0.6 eV)', '#d9480f'),
        ('t80', 'islands thinned to 80 %', '#1f4e9c'), ('t60', 'islands thinned to 60 %', '#6b8fd0'),
        ('resid', 'dried PBS residue (n 1.5, voids + 65 nm)', '#7a8191'),
        ('fT100agcl_amo1', 'top TiO2 AgCl + amorphised Ag', '#6f2dbd'), ('fT100agcl_v21', 'top TiO2 AgCl + voids 21 %', '#a855f7'),
        # round 10 (K_ runs)
        ('K:fT100_ig20', 'top TiO2 AgCl + AgCl interlayer 20 nm', '#14532d'), ('K:fTS100_ig10', 'top TiO2+SiO2 AgCl + interlayer 10 nm', '#166534'),
        ('K:fT100_t80', 'top TiO2 AgCl + islands 80 %', '#0e7490'), ('K:fTS100_t80', 'top TiO2+SiO2 AgCl + islands 80 %', '#155e75'),
        ('K:fTS100_amo1', 'top TiO2+SiO2 AgCl + amorphised Ag', '#7e22ce'), ('K:fT100_ig20_amo1', 'top TiO2 AgCl + interlayer 20 nm + amorphised', '#581c87')]
LO, HI = 590, 845


def measured():
    out = {}
    for k, f in (('PBS', 'fig2d_vlp0.csv'), ('VLP 10 ng/mL', 'fig2c_vlp10.csv')):
        d = np.genfromtxt(os.path.join(ROOT, 'data', f), delimiter=',', names=True); d = d[np.argsort(d['lambda_nm'])]
        rb, ra = np.interp(lam, d['lambda_nm'], d['R_before']) / 100, np.interp(lam, d['lambda_nm'], d['R_after']) / 100
        (l0, r0), (l1, r1) = M.dip(lam, rb, LO, HI), M.dip(lam, ra, LO, HI)     # measured spectra: deepest minimum (noisy flat bottom; as in version 1)
        out[k] = dict(before=rb, after=ra, dlam=l1 - l0, dR=100 * (r1 - r0), rise=100 * (np.interp(l0, lam, ra) - r0), dip0=l0, dip1=l1)
    return out


def main():
    meas = measured()
    spec, res = {}, {}
    for tag, lab, c in TAGS:
        name = (lambda s: f'K_{tag[2:]}_s{s}_x') if tag.startswith('K:') else (lambda s: f'H_{tag}_s{s}_x')
        rs = {s: D.load(name(s)) for s in (1, 2, 3)}; rs = {s: r for s, r in rs.items() if r}
        if rs: spec[tag] = np.mean([r[0] for s, r in rs.items() if s in (1, 2)], 0)       # same two realisations for every case; seed 3 only in the paired changes
        res[tag] = dict(label=lab, seeds=sorted(rs), runs=rs)
    if 'base' not in spec: sys.exit('base runs missing')
    lb, Rb = M.tamm_dip(lam, spec['base'])
    out = dict(levels={}, measured={k: {q: float(v[q]) for q in ('dlam', 'dR', 'rise', 'dip0', 'dip1')} for k, v in meas.items()})
    print(f'as deposited (SEM DBR): dip {lb:.1f} nm, R {100*Rb:.1f} %   (measured before: PBS {meas["PBS"]["dip0"]:.0f}, VLP {meas["VLP 10 ng/mL"]["dip0"]:.0f} nm)')
    for tag, lab, c in TAGS[1:]:
        if tag not in spec: print(f'{lab:44s} missing'); continue
        l, R = M.tamm_dip(lam, spec[tag])
        paired = []
        for s, r in res[tag]['runs'].items():
            b = res['base']['runs'].get(s)
            if b is not None:
                (l0, r0), (l1, r1) = M.tamm_dip(lam, b[0]), M.tamm_dip(lam, r[0])
                paired.append((l1 - l0, 100 * (r1 - r0)))
        v = dict(label=lab, dip=float(l), Rdip=float(R), dlam=float(l - lb), dR=float(100 * (R - Rb)),
                 rise=float(100 * (np.interp(lb, lam, spec[tag]) - Rb)), paired=paired,
                 paired_mean=[float(np.mean([a for a, b in paired])), float(np.mean([b for a, b in paired]))] if paired else None,
                 blue_side=float(100 * np.mean((spec[tag] - spec['base'])[(lam >= 550) & (lam <= lb - 15)])))
        out['levels'][tag] = v
        print(f"{lab:44s} dip {l:6.1f} nm  dlam {v['dlam']:+6.1f}  dR {v['dR']:+5.1f} %  rise at old dip {v['rise']:+5.1f} %  "
              f"blue side {v['blue_side']:+5.1f} %  paired: " + ', '.join(f'{a:+.0f} nm/{b:+.0f} %' for a, b in paired))
    for k, m in meas.items():
        print(f"measured {k:13s}: dlam {m['dlam']:+.0f} nm  dR {m['dR']:+.1f} %  rise at old dip {m['rise']:+.0f} %")
    # Ag on glass (Fig. S3c,d): mean change of R over 450-700 nm vs the as-deposited film (same realisation)
    band = (lam >= 450) & (lam <= 700); g = {}
    for tag in ('amo1', 'amo2', 't80', 't60', 'resid'):
        v = []
        for s in (1, 2):
            a, b = M.load(f'HG_{tag}_s{s}_x'), M.load(f'LG_base_s{s}_bottom_x')
            if a and b: v.append(100 * np.mean((M.glass_side(np.interp(lam, a['lam'], a['R'])) - M.glass_side(np.interp(lam, b['lam'], b['R'])))[band]))
        if v: g[tag] = (float(np.mean(v)), float(np.std(v)))
    S3 = {}
    for k, f in (('PBS', 'figS3c_ag_pbs.csv'), ('VLP 10 ng/mL', 'figS3d_ag_vlp10.csv')):
        d = np.genfromtxt(os.path.join(ROOT, 'data', f), delimiter=',', names=True); d = d[np.argsort(d['lambda_nm'])]
        S3[k] = float(np.mean(np.interp(lam[band], d['lambda_nm'], d['R_after'] - d['R_before'])))
    out['glass'] = g; out['glass_measured'] = S3
    print('Ag on glass dR 450-700 nm:', {k: f'{a:+.1f} +- {b:.1f} %' for k, (a, b) in g.items()}, ' measured:', {k: f'{v:+.1f} %' for k, v in S3.items()})
    json.dump(out, open(os.path.join(ROOT, 'results', 'round9.json'), 'w'), indent=1, default=float)
    # ---- figures
    fig, ax = plt.subplots(1, 2, figsize=(13.5, 4.8), sharey=True)
    for tag, lab, c in TAGS:
        if tag in spec and (tag == 'base' or tag.startswith(('fT', 'f2')) or tag.startswith('K:')) and '_amo' not in tag and '_v21' not in tag and '_t80' not in tag:
            ax[0].plot(lam, 100 * spec[tag], c=c, lw=2.4 if tag == 'base' else 1.6, label=lab)
    for tag, lab, c in TAGS:
        if tag in spec and (tag == 'base' or not tag.startswith(('fT', 'f2', 'K:')) or '_amo' in tag or '_v21' in tag or '_t80' in tag):
            ax[1].plot(lam, 100 * spec[tag], c=c, lw=2.4 if tag == 'base' else 1.6, ls='-' if ('_' in tag or tag == 'base') else '--', label=lab)
    for a, t in zip(ax, ('(a) pore filling of the layers under the silver', '(b) silver changes, residue and combinations')):
        a.set_xlim(540, 850); a.set_ylim(0, 100); a.set_xlabel('wavelength (nm)'); a.set_title(t, loc='left', fontsize=10.5); a.legend(fontsize=7.5)
    ax[0].set_ylabel('R from the glass side (%)')
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, 'figures', 'fig_r9_spectra.png')); plt.close(fig)
    fig, ax = plt.subplots(figsize=(7.6, 5.0))
    for tag, lab, c in TAGS[1:]:
        if tag in out['levels']:
            v = out['levels'][tag]; ax.plot(v['dlam'], v['rise'], 'D' if tag.startswith('K:') else ('o' if not tag.startswith('f') else 's'), c=c, ms=8)
            ax.annotate(tag.replace('K:', ''), (v['dlam'], v['rise']), (4, 4), textcoords='offset points', fontsize=8)
    for k, m in meas.items():
        ax.plot(m['dlam'], m['rise'], '*', ms=16, c='#9a3412' if 'VLP' in k else '#4a5263'); ax.annotate('measured ' + k, (m['dlam'], m['rise']), (6, -16 if 'VLP' in k else 8), textcoords='offset points', fontsize=8.5, weight='bold')
    ax.axhline(0, c='0.6', lw=0.8); ax.axvline(0, c='0.6', lw=0.8)
    ax.set_xlabel('shift of the reflectance minimum (nm)'); ax.set_ylabel('rise of R at the old dip wavelength (%)')
    ax.set_title('round 9: which change reproduces the measurement? (SEM-thickness porous DBR)', fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, 'figures', 'fig_r9_map.png')); plt.close(fig)


if __name__ == '__main__':
    main()
