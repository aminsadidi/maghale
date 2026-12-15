"""Figures for the supervisor report on the trimer campaign and the entanglement proposal (Dec 2026):
fig_t4_entangle (concurrence vs fine-structure splitting; Purcell of both polarizations vs position),
fig_t5_best_geom (top view of the best geometry with the computed emitter positions). Prints the numbers used in the report."""
import glob, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
HB = 0.6582119569; g0 = HB / 1.5
R5 = 'isi/results/pc_trimer/results/h5/'


def read(fn):
    f = open(fn); h = f.readline(); hd = f.readline().strip().split(','); v = [float(x) for x in f.readline().split(',')]
    return h[2:].split(' | ')[0], dict(zip(hd, v))


def tensor(c, p):
    Fx, Fy, Fd = c[f'Fp_x_{p}'], c[f'Fp_y_{p}'], c[f'Fp_d_{p}']; Fxy = Fd - (Fx + Fy) / 2
    w = np.linalg.eigvalsh([[Fx, Fxy], [Fxy, Fy]]); dL = -0.5 * g0 * (c[f'ReG_x_{p}'] - c[f'ReG_y_{p}'])
    return w[1], w[0], dL, c[f'T_x_{p}'] / Fx


def conc(gH, gV, d):
    G = gH + gV; return 2 * gH * gV / G / abs(G / 2 + 1j * d)


cases = {'dimer R=20 nm (centre)': ('L284_R20_dimer', 'c', 'C3'),
         'trimer R=20 nm, phi=90, y=5 nm': ('L284_R20_c0_172_a90_L3_284', 'y5', 'C0'),
         'trimer R=25 nm, phi=90, y=5 nm': ('L288_R25_c0_169_a90_L3_288', 'y5', 'C2')}
# find the keys by label (tip on the circle: rtip = 0)
lab = {}
for fn in glob.glob(R5 + '*/lam_1550.csv'):
    try:
        l, c = read(fn); lab[l] = (fn, c)
    except Exception:
        pass
want = {'dimer R=20 nm (centre)': ('dimer R=20 L=284', 'c', 'C3'),
        'trimer R=20 nm, phi=90, y=5 nm': ('ring R=20 phi=90 rtip=0 L=284 L3=284', 'y5', 'C0'),
        'trimer R=25 nm, phi=90, y=5 nm': ('ring R=25 phi=90 rtip=0 L=288 L3=288', 'y5', 'C2')}
fss = np.linspace(0, 60, 121)
fig, ax = plt.subplots(1, 2, figsize=(9.5, 3.6))
for name, (l, p, col) in want.items():
    fn, c = lab[l]; F1, F2, dL, eta = tensor(c, p)
    ax[0].plot(fss, [conc(F1 * g0, F2 * g0, s + abs(dL)) for s in fss], color=col, lw=2, label=f'{name}: Fp {F1:.0f}/{F2:.1f}')
    print(f'{name:34s} {l:40s} Fp1={F1:.1f} Fp2={F2:.1f} dLamb={dL:.2f} ueV eta_x={eta:.2f}',
          'C(0,10,20,40)=', ' '.join(f'{conc(F1 * g0, F2 * g0, s + abs(dL)):.3f}' for s in (0, 10, 20, 40)))
for F, ls in ((15, '--'), (25, ':')):
    ax[0].plot(fss, [conc(F * g0, F * g0, s) for s in fss], 'k', ls=ls, lw=1.3, label=f'balanced dielectric cavity, Fp = {F}')
ax[0].set_xlabel('fine-structure splitting of the quantum dot (ueV)'); ax[0].set_ylabel('concurrence (ideal cascade)')
ax[0].set_ylim(0, 1.05); ax[0].legend(frameon=False, fontsize=7, loc='center right'); ax[0].set_title('a', loc='left')
# Purcell of both polarizations vs emitter height y (positions c, y5, y10)
ys = (0, 5, 10)
for name, (l, p, col) in want.items():
    fn, c = lab[l]; v = [tensor(c, q) for q in ('c', 'y5', 'y10')]
    ax[1].plot(ys, [x[0] for x in v], 'o-', color=col, label=name.replace(', y=5 nm', '') + ', strong axis')
    ax[1].plot(ys, [x[1] for x in v], 's--', color=col, mfc='white', label=name.replace(', y=5 nm', '') + ', weak axis')
ax[1].set_yscale('log'); ax[1].set_xlabel('emitter height above the gap centre, y (nm)'); ax[1].set_ylabel('Purcell factor')
ax[1].set_xticks(ys); ax[1].legend(frameon=False, fontsize=6.5); ax[1].set_title('b', loc='left')
fig.tight_layout(); fig.savefig('isi/figures/fig_t4_entangle.png', dpi=200); plt.close(fig)
for name, (l, p, col) in want.items():
    fn, c = lab[l]
    for q in ('c', 'y5', 'y10'):
        F1, F2, dL, eta = tensor(c, q); print(f'   {name:34s} {q:4s} Fp {F1:6.1f}/{F2:6.1f} dLamb {dL:6.1f} C20={conc(F1 * g0, F2 * g0, 20 + abs(dL)):.3f}')

# top view of the best geometry
fig, ax = plt.subplots(figsize=(5.2, 3.6))
D, R, L, L3 = 60, 20, 284, 284
def rod(x0, y0, w, h):
    ax.add_patch(FancyBboxPatch((x0 + D / 2 if w > h else x0, y0 if w > h else y0 + D / 2), w - D if w > h else w, h if w > h else h - D,
                                boxstyle=f'round,pad=0,rounding_size={D / 2}', fc='#d9b44a', ec='#8a6d1a', lw=1, mutation_aspect=1))
for xs in (-R - L, R):
    ax.add_patch(FancyBboxPatch((xs, -D / 2), L, D, boxstyle=f'round,pad=0,rounding_size={D / 2 - 0.1}', fc='#d9b44a', ec='#8a6d1a'))
ax.add_patch(FancyBboxPatch((-D / 2, R), D, L3, boxstyle=f'round,pad=0,rounding_size={D / 2 - 0.1}', fc='#d9b44a', ec='#8a6d1a'))
ax.add_patch(plt.Circle((0, 0), R, fill=False, ls='--', color='0.4'))
ax.plot([0, 0, 0], [0, 5, 10], 'o', color='C0', ms=4); ax.plot(0, 5, '*', color='C3', ms=13)
ax.annotate('emitter, y = 5 nm', (0, 5), (35, 45), fontsize=8, arrowprops=dict(arrowstyle='->', lw=0.7))
ax.annotate('circle R = 20 nm', (14, -14), (40, -60), fontsize=8, arrowprops=dict(arrowstyle='->', lw=0.7))
ax.text(-160, -55, 'arm L = 284 nm', fontsize=8); ax.text(35, 160, 'third rod L3 = 284 nm\n(phi = 90 deg, tip on the circle)', fontsize=8)
ax.set_xlim(-200, 200); ax.set_ylim(-80, 220); ax.set_aspect('equal'); ax.set_xlabel('x (nm)'); ax.set_ylabel('y (nm)')
ax.set_title('best geometry for entanglement (1550 nm), top view; D = 60 nm, n = 1.5', fontsize=8.5)
fig.tight_layout(); fig.savefig('isi/figures/fig_t5_best_geom.png', dpi=200); plt.close(fig)
