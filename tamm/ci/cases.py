"""All 3D Meep cases of the Tamm-device study (one entry = one film3d.py run). Names are unique and become the result file names.
Groups: V validation (flat film vs analytic), I island film baseline (4 realisations, both incidences, both polarisations),
C convergence (resolution, cell size), M silver modifications (extra Drude damping, thinning), W water on top,
S particles (VLP n = 1.48 and PS n = 1.59, 100 nm) on the film, D full device (film + DBR + glass) for the cascade check."""
DBR = [[1.93, 0.0752 * 0.97], [1.435, 0.1006 * 0.97]] * 5          # film-side first: TiO2 / SiO2 (fit of Fig. 1, TD thickness scale)


def cases():
    C = []
    add = lambda name, **k: C.append((name, k))
    for res in (300,):
        for inc in ('top', 'bottom'):
            add(f'V_flat_r{res}_{inc}', film='flat', P=0.02, res=res, inc=inc)
    for seed in (1, 2, 3, 4):
        for inc in ('top', 'bottom'):
            for pol in ('x', 'y'):
                add(f'I_s{seed}_{inc}_{pol}', film='islands', seed=seed, P=0.3, res=200, inc=inc, pol=pol)
    for inc in ('top', 'bottom'):
        add(f'C_s1_r300_{inc}_x', film='islands', seed=1, P=0.3, res=300, inc=inc, pol='x')
        for pol in ('x', 'y'):
            add(f'C_s1_P45_{inc}_{pol}', film='islands', seed=1, P=0.45, res=200, inc=inc, pol=pol)
    for seed in (1, 2):
        for inc in ('top', 'bottom'):
            for tag, k in (('dg05', dict(dg_extra=0.05 / 1.23984)), ('dg10', dict(dg_extra=0.10 / 1.23984)), ('dg20', dict(dg_extra=0.20 / 1.23984)),
                           ('thin85', dict(t_scale=0.85)), ('thin70', dict(t_scale=0.70))):
                add(f'M_{tag}_s{seed}_{inc}_x', film='islands', seed=seed, P=0.3, res=200, inc=inc, pol='x', **k)
    for inc in ('top', 'bottom'):
        add(f'W_s1_{inc}_x', film='islands', seed=1, P=0.3, res=200, inc=inc, pol='x', n_top=1.333)
    for tag, sph in (('ref', None), ('vlp', dict(d=0.1, n=1.48)), ('ps', dict(d=0.1, n=1.59))):
        for inc in ('top', 'bottom'):
            for pol in ('x', 'y'):
                add(f'S_{tag}_P40_{inc}_{pol}', film='islands', seed=1, P=0.4, res=200, inc=inc, pol=pol, zref=0.18, sphere=sph)
    for inc in ('top', 'bottom'):
        add(f'D_s1_{inc}_x', film='islands', seed=1, P=0.3, res=200, inc=inc, pol='x', stack=DBR, nsub=1.52, nb=1.93)
    # ---- round 2: what the PBS / VLP exposure does to the silver. Ag on glass (compare with Fig. S3c,d) and in the device.
    for seed in (1, 2):
        for inc in ('top', 'bottom'):
            base = dict(film='islands', seed=seed, P=0.3, res=200, inc=inc, pol='x')
            mods = (('base', {}), ('agcl3', dict(shell=dict(t=0.003, n=2.07))), ('agcl6', dict(shell=dict(t=0.006, n=2.07))),
                    ('prot5', dict(shell=dict(t=0.005, n=1.45))), ('cov75', dict(void=0.25)), ('cov65', dict(void=0.35)),
                    ('shrink90', dict(d_scale=0.9, t_scale=0.9)), ('dg10', dict(dg_extra=0.10 / 1.23984)))
            for tag, k in mods:
                if tag in ('agcl3', 'agcl6', 'prot5', 'cov75', 'cov65', 'shrink90'):
                    add(f'M2_{tag}_s{seed}_{inc}_x', **dict(base, **k))                       # in the device (film on TiO2)
                add(f'G_{tag}_s{seed}_{inc}_x', **dict(base, nb=1.52, **k))                    # on glass, as in Fig. S3c,d
    # ---- round 3: everything as the FULL device (film + DBR + glass, light from the glass side as in the experiment), because the
    # zeroth-order cascade misses the coupling of the film's diffraction orders and near field to the DBR (cascade check, D runs).
    dev = dict(film='islands', P=0.3, res=200, inc='bottom', pol='x', stack=DBR, nsub=1.52, nb=1.93)
    mods = (('base', {}), ('agcl3', dict(shell=dict(t=0.003, n=2.07))), ('agcl6', dict(shell=dict(t=0.006, n=2.07))),
            ('prot5', dict(shell=dict(t=0.005, n=1.45))), ('cov75', dict(void=0.25)), ('cov65', dict(void=0.35)),
            ('shrink90', dict(d_scale=0.9, t_scale=0.9)), ('thin85', dict(t_scale=0.85)), ('dg10', dict(dg_extra=0.10 / 1.23984)),
            ('dg20', dict(dg_extra=0.20 / 1.23984)))
    for seed in (1, 2):
        for tag, k in mods:
            if seed == 1 and tag == 'base': continue                                      # = D_s1_bottom_x
            add(f'DV_{tag}_s{seed}_x', **dict(dev, seed=seed, **k))
    for seed in (3, 4):
        add(f'DV_base_s{seed}_x', **dict(dev, seed=seed))
    add('DV_base_s1_y', **dict(dev, seed=1, pol='y'))
    for tag, sph in (('ref', None), ('vlp', dict(d=0.1, n=1.48)), ('ps', dict(d=0.1, n=1.59))):
        add(f'DV_{tag}_P40_s1_x', **dict(dev, seed=1, P=0.4, zref=0.18, sphere=sph))
    # ---- round 4: large cells (P = 0.8 um, ~280 grains) to remove the lattice artefacts of the small periodic cells (P = 0.3 um behaves
    # like a grating: Rayleigh anomalies at n P = 0.3-0.58 um) and the realisation scatter. Film on glass (Fig. S3c,d) and on TiO2 (Tamm side).
    big = dict(film='islands', P=0.8, res=200, pol='x')
    mods4 = (('base', {}), ('agcl3', dict(shell=dict(t=0.003, n=2.07))), ('agcl6', dict(shell=dict(t=0.006, n=2.07))),
             ('prot5', dict(shell=dict(t=0.005, n=1.45))), ('cov75', dict(void=0.25)), ('cov65', dict(void=0.35)),
             ('shrink90', dict(d_scale=0.9, t_scale=0.9)), ('thin85', dict(t_scale=0.85)), ('dg10', dict(dg_extra=0.10 / 1.23984)),
             ('dg20', dict(dg_extra=0.20 / 1.23984)))
    for seed in (1, 2):
        add(f'LG_base_s{seed}_top_x', **dict(big, seed=seed, nb=1.52, inc='top'))
        for tag, k in mods4:
            add(f'LG_{tag}_s{seed}_bottom_x', **dict(big, seed=seed, nb=1.52, inc='bottom', **k))
            add(f'LT_{tag}_s{seed}_bottom_x', **dict(big, seed=seed, nb=1.93, inc='bottom', **k))
    # ---- round 5: fine sweep of the silver loss (round 4: only dissolution reproduces the sign of the Ag-on-glass change and gives a
    # large red shift, but coverage 75 % overshoots, +185 nm vs +90 nm measured). Same seed -> the remaining grains are a subset of the
    # as-deposited ones (random sequential deposition stops earlier), i.e. a paired comparison. Three realisations.
    mods5 = (('v17', dict(void=0.17)), ('v19', dict(void=0.19)), ('v21', dict(void=0.21)), ('v23', dict(void=0.23)),
             ('sh97', dict(d_scale=0.97, t_scale=0.97)), ('sh94', dict(d_scale=0.94, t_scale=0.94)))
    for seed in (1, 2, 3):
        for tag, k in mods5 + ((('base', {}),) if seed == 3 else ()):
            add(f'LG_{tag}_s{seed}_bottom_x', **dict(big, seed=seed, nb=1.52, inc='bottom', **k))
            add(f'LT_{tag}_s{seed}_bottom_x', **dict(big, seed=seed, nb=1.93, inc='bottom', **k))
    # ---- round 6: FULL device with large cells (film + DBR + glass, P = 0.8 um, light from the glass side). Round 5 (zeroth-order
    # cascade) shows the Tamm dip filling and a broad minimum near 800 nm taking over; this checks it without the cascade approximation
    # (diffracted light in the DBR and the near-field coupling included).
    fv = dict(film='islands', P=0.8, res=200, inc='bottom', pol='x', stack=DBR, nsub=1.52, nb=1.93)
    for seed in (1, 2):
        for tag, k in (('base', {}), ('v21', dict(void=0.21)), ('cov65', dict(void=0.35)), ('sh94', dict(d_scale=0.94, t_scale=0.94)),
                       ('shrink90', dict(d_scale=0.9, t_scale=0.9))):
            add(f'FV_{tag}_s{seed}_x', **dict(fv, seed=seed, **k))
    # ---- round 7: silver changes alone (rounds 5, 6) switch the minimum to ~780 nm instead of moving the Tamm dip continuously; in 1D
    # only a layer at the Ag / TiO2 interface (delamination gap, hydrated or AgCl interlayer) gives the measured continuous red shift with
    # the old dip filling up. Full device with such an interlayer under the as-deposited island film.
    for seed in (1, 2):
        for tag, n, g in (('g133_40', 1.333, 0.040), ('g133_80', 1.333, 0.080), ('g207_20', 2.07, 0.020), ('g207_40', 2.07, 0.040)):
            add(f'FG_{tag}_s{seed}_x', **dict(fv, seed=seed, stack=[[n, g]] + DBR))
    # ---- round 8: grid convergence of the main result (full device, P = 0.4 um): 5 nm vs 3.3 nm grid, without / with the AgCl interlayer
    for res in (200, 300):
        for seed in (1, 2):
            add(f'CV_base_r{res}_s{seed}_x', **dict(fv, P=0.4, res=res, seed=seed))
            add(f'CV_g207_40_r{res}_s{seed}_x', **dict(fv, P=0.4, res=res, seed=seed, stack=[[2.07, 0.040]] + DBR))
    # ---- round 9 (Dec 2026, after the comments of G. M. Paterno and A. Rossini). (a) DBR with the SEM thicknesses 110 / 90 nm and the
    # porosity that then fits Fig. 1 (44 % SiO2, 38 % TiO2; Bruggeman; their own TMM uses 43 %): optically equivalent for the bare DBR
    # (rms 3.1 % vs 2.8 %) but with large pores. (b) Filling of the pores of the top layers under the silver (AgCl from the converted silver,
    # dried buffer salt n = 1.5) instead of an extra interlayer. (c) Amorphised silver (lower plasma frequency, higher damping), uniform
    # thinning of the islands, dried PBS residue in the voids and on top (spectra were taken dry without washing). (d) Combinations.
    # Indices at 620 nm from tmm.porous (Bruggeman, pore content mixed first).
    nT = dict(air=1.6822, agcl50=1.8878, agcl100=2.1098, salt=1.8856, water=1.8179)
    nS = dict(air=1.2504, agcl100=1.7169, water=1.4024)
    def dbrH(t1='air', s1='air', pairs_water=0):
        L = []
        for k in range(5):
            ti = 'water' if k < pairs_water else (t1 if k == 0 else 'air'); si = 'water' if k < pairs_water else (s1 if k == 0 else 'air')
            L += [[nT[ti], 0.090], [nS[si], 0.110]]
        return L
    hv = dict(film='islands', P=0.8, res=200, inc='bottom', pol='x', nsub=1.52, nb=1.6822)
    amo1 = dict(wp_scale=0.9, dg_extra=0.3 / 1.23984); amo2 = dict(wp_scale=0.8, dg_extra=0.6 / 1.23984)
    resid = dict(top_layer=dict(n=1.5, t=0.065), zref=0.12)
    mods9 = (('base', dict(stack=dbrH())),
             ('fT50agcl', dict(stack=dbrH('agcl50'))), ('fT100agcl', dict(stack=dbrH('agcl100'))),
             ('fTS100agcl', dict(stack=dbrH('agcl100', 'agcl100'))), ('fT100salt', dict(stack=dbrH('salt'))),
             ('f2pw', dict(stack=dbrH(pairs_water=2))),
             ('amo1', dict(stack=dbrH(), **amo1)), ('amo2', dict(stack=dbrH(), **amo2)),
             ('t80', dict(stack=dbrH(), t_scale=0.8)), ('t60', dict(stack=dbrH(), t_scale=0.6)),
             ('resid', dict(stack=dbrH(), **resid)),
             ('fT100agcl_amo1', dict(stack=dbrH('agcl100'), **amo1)), ('fT100agcl_v21', dict(stack=dbrH('agcl100'), void=0.21)))
    for seed in (1, 2):
        for tag, k in mods9:
            add(f'H_{tag}_s{seed}_x', **dict(hv, seed=seed, **k))
    gl = dict(film='islands', P=0.8, res=200, pol='x', nb=1.52, inc='bottom')          # Ag on glass (Fig. S3c,d) for the new silver changes
    for seed in (1, 2):
        for tag, k in (('amo1', amo1), ('amo2', amo2), ('t80', dict(t_scale=0.8)), ('t60', dict(t_scale=0.6)), ('resid', resid)):
            add(f'HG_{tag}_s{seed}_x', **dict(gl, seed=seed, **k))
    # ---- round 10: the pore filling of round 9 gives about half of the measured shift with the right rise at the old dip. Combinations
    # that add optical path (thin AgCl interlayer on top of the filled pores) and that thin or amorphise the remaining silver (these
    # reproduce the Ag-on-glass controls), and a third realisation of the main round-9 cases.
    for seed in (1, 2):
        for tag, k in (('fT100_ig20', dict(stack=[[2.07, 0.020]] + dbrH('agcl100'))),
                       ('fTS100_ig10', dict(stack=[[2.07, 0.010]] + dbrH('agcl100', 'agcl100'))),
                       ('fT100_t80', dict(stack=dbrH('agcl100'), t_scale=0.8)), ('fTS100_t80', dict(stack=dbrH('agcl100', 'agcl100'), t_scale=0.8)),
                       ('fTS100_amo1', dict(stack=dbrH('agcl100', 'agcl100'), **amo1)),
                       ('fT100_ig20_amo1', dict(stack=[[2.07, 0.020]] + dbrH('agcl100'), **amo1))):
            add(f'K_{tag}_s{seed}_x', **dict(hv, seed=seed, **k))
    for tag, k in mods9:
        if tag in ('base', 'fT100agcl', 'fTS100agcl'):
            add(f'H_{tag}_s3_x', **dict(hv, seed=3, **k))
    # ---- round 11 (final checks before the revised report). (B) mass-consistent conversion: every nm of AgCl formed removes 1/2.5 nm of
    # silver from the islands (molar volumes 25.8 / 10.3 cm3/mol): top TiO2 pores (38 % of 90 nm = 34 nm AgCl -> 13.7 nm Ag of 33),
    # removed as uniform thinning or as dissolution (larger voids). (E) predictions the authors can measure on their samples: R from the
    # film side (and T) of the as-deposited and converted devices. (F) grid convergence (5 vs 3.3 nm) of the best combination with the
    # SEM DBR. (C) more amorphisation points (plasma frequency and damping separately), in the device and on glass.
    for seed in (1, 2):
        for tag, k in (('m50', dict(stack=dbrH('agcl50'), t_scale=0.79)), ('m100', dict(stack=dbrH('agcl100'), t_scale=0.585)),
                       ('m100v', dict(stack=dbrH('agcl100'), void=0.50)),
                       ('m100ig10', dict(stack=[[2.07, 0.010]] + dbrH('agcl100'), t_scale=0.46)),
                       ('am_wp95_g15', dict(stack=dbrH(), wp_scale=0.95, dg_extra=0.15 / 1.23984)),
                       ('am_wp100_g50', dict(stack=dbrH(), dg_extra=0.5 / 1.23984)), ('am_wp85_g0', dict(stack=dbrH(), wp_scale=0.85))):
            add(f'Q_{tag}_s{seed}_x', **dict(hv, seed=seed, **k))
        for tag, k in (('base', dict(stack=dbrH())), ('best', dict(stack=[[2.07, 0.020]] + dbrH('agcl100'))),
                       ('m100', dict(stack=dbrH('agcl100'), t_scale=0.585))):
            add(f'Q_top_{tag}_s{seed}_x', **dict(hv, seed=seed, inc='top', **k))
        for tag, k in (('am_wp95_g15', dict(wp_scale=0.95, dg_extra=0.15 / 1.23984)), ('am_wp100_g50', dict(dg_extra=0.5 / 1.23984)),
                       ('am_wp85_g0', dict(wp_scale=0.85))):
            add(f'QG_{tag}_s{seed}_x', **dict(gl, seed=seed, **k))
        for res in (200, 300):
            add(f'Q_cv_base_r{res}_s{seed}_x', **dict(hv, P=0.4, res=res, seed=seed, stack=dbrH()))
            add(f'Q_cv_best_r{res}_s{seed}_x', **dict(hv, P=0.4, res=res, seed=seed, stack=[[2.07, 0.020]] + dbrH('agcl100')))
    return C


if __name__ == '__main__':
    c = cases(); print(len(c), 'cases'); [print(n) for n, k in c]
