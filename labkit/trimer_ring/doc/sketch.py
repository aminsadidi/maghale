"""To-scale sketch of the ring-trimer families and allowed angles (same geometry rules as tr_geom.m).
usage: python labkit/trimer_ring/doc/sketch.py -> labkit/trimer_ring/doc/ring_trimer_geometry.png"""
import os, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon
D, L = 60, 272; HERE = os.path.dirname(os.path.abspath(__file__))
def seg(c, u, Lr): a = (Lr - D) / 2; return c - a * u, c + a * u
def sd(p1, q1, p2, q2):
    best = 1e9
    for s in np.linspace(0, 1, 201):
        p = p1 + s * (q1 - p1); d2 = q2 - p2; t = np.clip(np.dot(p - p2, d2) / np.dot(d2, d2), 0, 1); best = min(best, np.linalg.norm(p - p2 - t * d2))
    return best
def caps(R, L3, fam, a, rt=0):
    cs = [(np.array([-(R + L / 2), 0.]), np.array([1., 0]), L), (np.array([R + L / 2, 0.]), np.array([1., 0]), L)]
    if fam == 'ring': u = np.array([np.cos(np.radians(a)), np.sin(np.radians(a))]); t = (R + rt) * u
    else: u = np.array([0., 1]); t = np.array([a, D / 2 + 10])
    cs.append((t + u * L3 / 2, u, L3)); return cs
def ok(cs):
    m = 1e9
    for i in range(3):
        for j in range(i + 1, 3):
            m = min(m, sd(*seg(*cs[i]), *seg(*cs[j])) - D)
    return m
def draw(ax, cs, col='#e9c46a'):
    for c, u, Lr in cs:
        a = (Lr - D) / 2; th = np.arctan2(u[1], u[0]); p1, p2 = c - a * u, c + a * u
        s1 = np.linspace(th + np.pi / 2, th + 3 * np.pi / 2, 30); s2 = np.linspace(th - np.pi / 2, th + np.pi / 2, 30)
        X = np.r_[p1[0] + 30 * np.cos(s1), p2[0] + 30 * np.cos(s2)]; Y = np.r_[p1[1] + 30 * np.sin(s1), p2[1] + 30 * np.sin(s2)]
        ax.add_patch(Polygon(np.c_[X, Y], fc=col, ec='#8a6d1d', lw=1.2))
print('allowed phi (min rod gap >= 5 nm), L3 = 272:')
for R in (20, 25, 30, 40):
    al = [p for p in (45, 52.5, 60, 67.5, 75, 82.5, 90) if ok(caps(R, 272, 'ring', p)) >= 5]
    print(f'  R = {R}: {al}   (gap R3-dimer at 90 deg: {ok(caps(R, 272, "ring", 90)):.1f} nm)')
fig, ax = plt.subplots(1, 3, figsize=(16, 5.6))
R = 30
for a in ax:
    a.set_aspect('equal'); a.set_xlim(-340, 340); a.set_ylim(-110, 400); a.axis('off')
    a.add_patch(Circle((0, 0), R, fill=False, ls='--', ec='#1f4e9c', lw=1.2)); a.plot(0, 0, 'o', c='#9a3412', ms=5)
for p, al in ((90, 1), (75, .55), (60, .3)):
    cs = caps(R, 272, 'ring', p); draw(ax[0], cs[:2]); draw(ax[0], [cs[2]], col=(0.91, 0.77, 0.42, al))
ax[0].set_title('(a) RING: R3 tip on the circle (radius R = gap/2),\nrotated by phi (60, 75, 90 deg shown; 180 - phi = mirror)', fontsize=10.5)
for x, al in ((0, 1), (60, .5), (150, .3)):
    cs = caps(R, 272, 'shift', x); draw(ax[1], cs[:2]); draw(ax[1], [cs[2]], col=(0.91, 0.77, 0.42, al))
ax[1].set_title('(b) SHIFT: vertical R3, tip 10 nm above the dimer,\nmoved sideways (xoff = 0, 60, 150 nm; -xoff = mirror)', fontsize=10.5)
for rt, al in ((0, 1), (20, .5), (40, .3)):
    cs = caps(R, 272, 'ring', 90, rt); draw(ax[2], cs[:2]); draw(ax[2], [cs[2]], col=(0.91, 0.77, 0.42, al))
ax[2].set_title('(c) TIP: R3 tip moved out from the circle\n(rtip = 0, 20, 40 nm); DUAL = same with R3 tuned to the other band', fontsize=10.5)
ax[0].text(0, -60, 'emitter at the centre; dimer tips on the circle', ha='center', fontsize=9, color='0.3')
fig.tight_layout(); fig.savefig(os.path.join(HERE, 'ring_trimer_geometry.png'), dpi=150, bbox_inches='tight')
