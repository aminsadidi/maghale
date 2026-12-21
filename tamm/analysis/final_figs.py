"""Figures of the revised report (December 2026): fig_r10_authors (their TMM reproduced; layer-order sensitivity of the planar dip),
fig_r11_map (response map, paired changes with the realisation range), fig_r11_glass (Ag-on-glass controls of all silver changes).
usage: python tamm/analysis/final_figs.py"""
import json, os, sys
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); sys.path.insert(0, HERE)
import authors_tmm as A, round11 as Q, round9 as R9, device3d_full as D, mechanisms3d as M  # noqa: E402
plt.rcParams.update({'font.size': 10.5, 'axes.linewidth': 0.9, 'xtick.direction': 'in', 'ytick.direction': 'in', 'legend.frameon': False,
                     'savefig.bbox': 'tight', 'savefig.dpi': 200, 'axes.grid': True, 'grid.color': '#ecebe6'})
FIG = os.path.join(ROOT, 'figures'); lam = D.lam


def fig_authors():
    G = np.genfromtxt(os.path.join(ROOT, 'data', 'figS6_tmm_model_grid.csv'), delimiter=',', skip_header=1)
    S = np.genfromtxt(os.path.join(ROOT, 'data', 'figS6_tmm.csv'), delimiter=',', names=True)
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.4))
    a = ax[0]
    a.plot(S['lambda_nm'], 100 * S['DBR_exp'], c='0.55', lw=1.2, label='DBR measured')
    a.plot(G[:, 0], 100 * G[:, 1], c='#1f4e9c', lw=3.2, alpha=0.35, label='DBR, their TMM (Fig. S6 data)')
    a.plot(A.LAM, 100 * A.model(ag=False), c='#1f4e9c', lw=1.2, ls='--', label='DBR, our port of their code (max |dR| 5e-6)')
    a.plot(S['lambda_nm'], 100 * S['TD_exp'], c='#e0a3a3', lw=1.2, label='Tamm device measured')
    a.plot(G[:, 0], 100 * G[:, 2], c='#9a3412', lw=3.2, alpha=0.35, label='Tamm device, their TMM (Fig. S6 data)')
    a.plot(A.LAM, 100 * A.model(), c='#9a3412', lw=1.2, ls='--', label='Tamm device, their code as printed')
    a.set_xlim(400, 850); a.set_ylim(0, 105); a.set_xlabel('wavelength (nm)'); a.set_ylabel('R (%)')
    a.set_title('(a) the authors\' transfer-matrix model, ported line by line', loc='left', fontsize=10.5); a.legend(fontsize=7.5)
    a = ax[1]
    for order, ls in (('code', '-'), ('device', '--')):
        for kw, lab, c in (({}, 'as deposited', 'k'), (dict(dgamma=0.3, wp_scale=0.9), 'amorphised Ag (+0.3 eV, wp x0.9)', '#9a3412'),
                           (dict(fill_top=(2.07, 1.0, 2)), 'AgCl in the pores of the two layers under Ag', '#2a7a4b')):
            a.plot(A.LAM, 100 * A.model(order=order, **kw), c=c, ls=ls, lw=1.5, label=f'{lab} ({"TiO2" if order == "code" else "SiO2"} first on glass)')
    a.set_xlim(540, 850); a.set_ylim(0, 105); a.set_xlabel('wavelength (nm)'); a.set_ylabel('R (%)')
    a.set_title('(b) their model: the same change, two layer orders', loc='left', fontsize=10.5); a.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_r10_authors.png')); plt.close(fig)


def fig_map():
    meas = R9.measured()
    fams = [('silver only', '#1f4e9c', 'o', [('H_amo1', 'amorph.'), ('H_amo2', 'amorph. strong'), ('Q_am_wp95_g15', ''), ('Q_am_wp100_g50', ''),
                                            ('Q_am_wp85_g0', ''), ('H_t80', 'thin 80 %'), ('H_t60', 'thin 60 %')]),
            ('dried PBS residue', '#7a8191', 'v', [('H_resid', 'residue')]),
            ('pore filling (AgCl, salt, water)', '#2a7a4b', 's', [('H_fT50agcl', ''), ('H_fT100agcl', 'TiO2 pores'), ('H_fTS100agcl', 'TiO2+SiO2 pores'),
                                                                 ('H_fT100salt', ''), ('H_f2pw', 'water')]),
            ('pores + thin AgCl interlayer', '#0f5132', 'D', [('K_fT100_ig20', '+20 nm'), ('K_fTS100_ig10', '+10 nm'), ('K_fT100_ig20_amo1', '+amorph.')]),
            ('mass-consistent (Ag removed)', '#d97706', 'P', [('Q_m50', '50 %'), ('Q_m100', '100 %, thinned'), ('Q_m100v', '100 %, dissolved'),
                                                             ('Q_m100ig10', '+10 nm')])]
    fig, ax = plt.subplots(figsize=(8.6, 5.6))
    pts = {}
    for name, c, mk, items in fams:
        first = True
        for tag, lab in items:
            try:
                v = Q.paired(tag, seeds=(1, 2, 3))
            except Exception:
                continue
            x, y = v['dlam_mean'], v['rise_mean']; pts[tag] = v
            ax.errorbar(x, y, xerr=[[x - min(v['dlam'])], [max(v['dlam']) - x]], fmt=mk, c=c, ms=8, capsize=2, lw=0.8, label=name if first else None)
            first = False
            if lab: ax.annotate(lab, (x, y), (5, 4), textcoords='offset points', fontsize=7.5, color=c)
    for k, m in meas.items():
        ax.plot(m['dlam'], m['rise'], '*', ms=17, c='#9a3412' if 'VLP' in k else '#4a5263')
        ax.annotate('measured ' + k, (m['dlam'], m['rise']), (-40, 10) if 'VLP' in k else (-30, -16), textcoords='offset points', fontsize=8.5, weight='bold', color='#9a3412' if 'VLP' in k else '#4a5263')
    ax.axhline(0, c='0.6', lw=0.8); ax.axvline(0, c='0.6', lw=0.8)
    ax.set_xlabel('shift of the Tamm dip (nm)   [bars: range over realisations]'); ax.set_ylabel('rise of R at the old dip wavelength (%)')
    ax.set_title('which change reproduces the measured response? (full 3D, porous DBR with SEM thicknesses)', fontsize=10)
    ax.legend(fontsize=8, loc='upper left')
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_r11_map.png')); plt.close(fig)
    return pts


def fig_glass():
    d = json.load(open(os.path.join(ROOT, 'results', 'round11.json')))['glass']
    rows = [('amorphised: wp x0.95, +0.15 eV', 'QG_am_wp95_g15'), ('amorphised: wp x0.85', 'QG_am_wp85_g0'), ('amorphised: +0.5 eV', 'QG_am_wp100_g50'),
            ('amorphised: wp x0.9, +0.3 eV', 'HG_amo1'), ('amorphised: wp x0.8, +0.6 eV', 'HG_amo2'), ('islands thinned to 80 %', 'HG_t80'),
            ('islands thinned to 60 %', 'HG_t60')]
    fig, ax = plt.subplots(figsize=(8.6, 3.8))
    for i, (lab, k) in enumerate(rows):
        m, s = d[k]; ax.barh(i, m, xerr=s, color='#1f4e9c' if 'thin' in lab else '#9a3412', alpha=0.85, capsize=3)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows], fontsize=8.5); ax.invert_yaxis()
    for v, lab, c in ((-5.5, 'measured PBS', '#4a5263'), (-12.1, 'measured VLP 10 ng/mL', '#9a3412')):
        ax.axvline(v, c=c, ls=':', lw=1.5); ax.text(v, len(rows) - 0.3, lab, fontsize=8, color=c, ha='center')
    ax.axvline(0, c='0.4', lw=0.8); ax.set_xlabel('change of R of Ag on glass, mean 450-700 nm (%)')
    ax.set_title('Ag film on glass (control of Fig. S3c,d): silver changes reproduce the measured drop', fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_r11_glass.png')); plt.close(fig)


if __name__ == '__main__':
    fig_authors(); p = fig_map(); fig_glass()
    for k, v in p.items(): print(f"{k:22s} shift {v['dlam_mean']:+6.1f} nm  dR {v['dR_mean']:+5.1f} %  rise {v['rise_mean']:+5.1f} %  n={len(v['dlam'])}")
