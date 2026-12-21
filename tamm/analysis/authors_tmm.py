"""Line-by-line Python port of the authors' MATLAB transfer-matrix model (Supporting Information of Rossini et al., arXiv:2601.03795 /
Nano Select-type journal doi:10.1002/nap2.70138, "Matlab Code"), used (1) to check that we reproduce their Fig. S6 curves exactly and
(2) to test every hypothesis of our study inside THEIR model, next to our 3D results.

Their model: air (n0 = 1) / Ag 33 nm (Drude, Maxwell-Garnett with filling factor 0.82 in air) / 5 x (TiO2 90 nm / SiO2 110 nm), both
Maxwell-Garnett with filling factor 0.57 in air / substrate ns = 1.45; reflectance from their formula (incidence from the substrate
side), normal incidence, no incoherent glass. Constants (2*3.14, 1240) kept as in their code.
usage: python tamm/analysis/authors_tmm.py -> prints the check and the hypothesis table, writes tamm/results/authors_tmm.json"""
import json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')

E = np.arange(1.0, 4.5 + 1e-9, 0.005)            # photon energy (eV), as in their loop
LAM = 1240.0 / E                                   # nm


def mg(eps, f, em=1.0):
    """their effective-medium line: Maxwell-Garnett, inclusion eps at volume fraction f in host em"""
    return em * (2 * (1 - f) * em + (1 + 2 * f) * eps) / ((2 + f) * em + (1 - f) * eps)


def ag_eps(dgamma=0.0, wp_scale=1.0):
    NC, mh, eps_i, e, eps0 = 5.76e28, 0.96 * 9.1e-31, 3.7, 1.6e-19, 8.85e-12
    Ep = 6.5821e-16 * np.sqrt(NC * e * e / (eps0 * mh)) * wp_scale
    g = 0.018 + dgamma
    return (eps_i - Ep ** 2 / (E ** 2 + g ** 2)) + 1j * (Ep ** 2 * g / (E * (E ** 2 + g ** 2)))


def n_tio2():
    ll = 1240.0 / (E * 1000)
    return np.sqrt(4.99 + 1 / (96.6 * ll ** 1.1) + 1 / (4.6 * ll ** 1.95))


def n_sio2():
    ll = 1240.0 / (E * 1000)
    return np.sqrt(1 + 0.6961663 * ll ** 2 / (ll ** 2 - 0.0684043 ** 2) + 0.4079426 * ll ** 2 / (ll ** 2 - 0.1162414 ** 2)
                   + 0.8974794 * ll ** 2 / (ll ** 2 - 9.896161 ** 2))


def layer(n, d):
    ph = 2 * 3.14 * n * d * E / 1240
    return np.array([[np.cos(ph), 1j * np.sin(ph) / n], [1j * n * np.sin(ph), np.cos(ph)]])


def mm(A, B):
    return np.einsum('ij...,jk...->ik...', A, B)


def model(fv=0.82, fv2=0.57, fv3=0.57, d1=33.0, d2=90.0, d3=110.0, dgamma=0.0, wp_scale=1.0, fill_top=None, inter=None, ag=True, order='code'):
    """fill_top: (n_fill, fraction of the pores) for the TiO2 layer next to the silver, i.e. the host of its pores becomes a mixture;
    inter: (n, d) layer between silver and DBR. Their layer order: (M2 M3)^5 * M1 = [TiO2/SiO2] x 5 then Ag (Ag next to n0)."""
    n0, ns = 1.0, 1.45
    eT, eS = n_tio2() ** 2, n_sio2() ** 2
    nT, nS = np.sqrt(mg(eT, fv2)), np.sqrt(mg(eS, fv3))
    nAg = np.conj(np.sqrt(mg(ag_eps(dgamma, wp_scale), fv)))
    M = np.broadcast_to(np.eye(2)[:, :, None], (2, 2, E.size)).astype(complex)
    # their r formula has the substrate as the incidence medium, so the product runs glass -> air: glass / TiO2 / SiO2 / ... / SiO2 / Ag / air;
    # in their model the layer touching the silver is the last SiO2 (in the real device, and in our fit, it is a TiO2 layer).
    # order='device': glass / SiO2 / TiO2 / ... / TiO2 / Ag (SiO2 first on the glass, TiO2 under the silver, as described for the device)
    for k in range(5):
        nTk, nSk = nT, nS
        if fill_top is not None and k == 4:
            nf, fr = fill_top[:2]; em = 1 + fr * (nf ** 2 - 1)    # pore content (linear mix of filled / empty pores) as MG host
            two = len(fill_top) > 2 and fill_top[2] == 2
            if order == 'code':
                nSk = np.sqrt(mg(eS, fv3, em))
                if two: nTk = np.sqrt(mg(eT, fv2, em))
            else:
                nTk = np.sqrt(mg(eT, fv2, em))
                if two: nSk = np.sqrt(mg(eS, fv3, em))
        pair = mm(layer(nTk, d2), layer(nSk, d3)) if order == 'code' else mm(layer(nSk, d3), layer(nTk, d2))
        M = mm(M, pair)
    if inter is not None: M = mm(M, layer(np.full(E.size, inter[0], complex), inter[1]))
    if ag: M = mm(M, layer(nAg, d1))
    a, b, c, d = M[0, 0], M[0, 1], M[1, 0], M[1, 1]
    r = ((a + b * n0) * ns - (c + d * n0)) / ((a + b * n0) * ns + (c + d * n0))
    return np.abs(r) ** 2


HYP = [('pores of the layer under Ag: 100 % AgCl', dict(fill_top=(2.07, 1.0))), ('pores of the layer under Ag: 50 % AgCl', dict(fill_top=(2.07, 0.5))),
       ('pores of the two layers under Ag: AgCl', dict(fill_top=(2.07, 1.0, 2))),
       ('pores of the layer under Ag: water', dict(fill_top=(1.333, 1.0))), ('AgCl interlayer 20 nm', dict(inter=(2.07, 20))),
       ('AgCl interlayer 40 nm', dict(inter=(2.07, 40))), ('layer under Ag AgCl + interlayer 20 nm', dict(fill_top=(2.07, 1.0), inter=(2.07, 20))),
       ('Ag thinned to 80 %', dict(d1=33 * 0.8)), ('Ag thinned to 60 %', dict(d1=33 * 0.6)), ('Ag filling factor 0.82 -> 0.6', dict(fv=0.6)),
       ('amorphised Ag: damping +0.3 eV, wp x0.9', dict(dgamma=0.3, wp_scale=0.9)), ('amorphised Ag: damping +0.6 eV, wp x0.8', dict(dgamma=0.6, wp_scale=0.8)),
       ('mass-consistent: layer under Ag AgCl + Ag 33 -> 13 nm', dict(fill_top=(2.07, 1.0), d1=13.3))]


def dip(R, lo=560, hi=800):
    m = (LAM > lo) & (LAM < hi); i = np.argmin(np.where(m, R, 9)); return LAM[i], R[i]


def main():
    G = np.genfromtxt(os.path.join(ROOT, 'data', 'figS6_tmm_model_grid.csv'), delimiter=',', skip_header=1)   # their model, their grid
    out = {}
    for name, kw, j in (('DBR', dict(ag=False), 1), ('TD', {}, 2)):
        R = model(**kw); dev = np.max(np.abs(R - G[:, j])); out[f'check_{name}'] = float(dev)
        print(f'reproduction of their Fig. S6 {name} curve with the parameters printed in their code: max |dR| = {dev:.2g}')
    lt, rt = dip(G[:, 2]); out['their_TD_curve_dip'] = dict(dip=float(lt), R=float(rt))
    print(f'   their published TD curve: dip {lt:.0f} nm, R {100*rt:.1f} % (the printed code gives the values below; the published TD curve was'
          f' probably computed with slightly different silver parameters)')
    for order in ('code', 'device'):
        run(order, out)
    json.dump(out, open(os.path.join(ROOT, 'results', 'authors_tmm.json'), 'w'), indent=1)


def run(order, out):
    R0 = model(order=order); l0, r0 = dip(R0); out[f'as_deposited_{order}'] = dict(dip=float(l0), R=float(r0))
    print(f'their model, layer order as in the {order}: as deposited dip {l0:.0f} nm, R {100*r0:.1f} %')
    out[f'hypotheses_{order}'] = {}
    for lab, kw in HYP:
        R = model(order=order, **kw); l, r = dip(R)
        out[f'hypotheses_{order}'][lab] = dict(dlam=float(l - l0), dR=float(100 * (r - r0)), rise=float(100 * (np.interp(l0, LAM[::-1], R[::-1]) - r0)))
        print(f'   {lab:52s} shift {l-l0:+6.1f} nm   dR {100*(r-r0):+5.1f} %   rise at old dip {out[f"hypotheses_{order}"][lab]["rise"]:+5.1f} %')


if __name__ == '__main__':
    main()
