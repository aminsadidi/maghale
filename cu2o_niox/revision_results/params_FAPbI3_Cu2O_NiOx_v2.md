# SCAPS-1D parameter table: FTO/SnO2/FAPbI3/Cu2O/NiOx/Metal

Thesis: Cu2O/NiOx bilayer HTL with a low-work-function back electrode (Amin, Univ. Kashan).
Status: approved by Amin 2026-12-06; **v2 2026-12-17**: corrected to match exactly what the SCAPS runs used (NiOx set B, Cu2O/NiOx interface level, Rs/Rsh) and extended with the revision runs (section 7).

Legend: **[Sx p.N T.k]** = source Sx, printed page N, Table k. **ASSUMED** = no published value
found; chosen openly and swept. **⚠** = conflict between sources or a suspected typo.
All values below were read from the paper itself (HTML table or PDF), not from a thesis or a
secondary summary, except where the note says "quoted via".

## Sources

| Id | Reference | What it gives |
|---|---|---|
| S1 | Stanić D., Kojić V., Bohač M., Čižmar T., Juraić K., Rath T., Gajović A., *Simulation and Optimization of FAPbI3 Perovskite Solar Cells with a BaTiO3 Layer for Efficiency Enhancement*, Materials 15 (2022) 7310, doi:10.3390/ma15207310 (open access) | Table 1 p.4: FTO and FAPbI3 (with an experimental device fitted in SCAPS 3.3.09); Table 2 p.5: experimental vs simulated J-V |
| S2 | Noman M., Shahzaib M., Jan S.T., Shah S.N., Khan A.D., *26.48% efficient and stable FAPbI3 perovskite solar cells employing SrCu2O2 as HTL*, RSC Adv. 13 (2023) 1892-1905, doi:10.1039/d2ra06535e | Table 1 p.1893: FAPbI3 (refs: Galkowski EES 2016; Nine JOSA B 2020) |
| S3 | Rahman M.B., Noor-E-Ashrafi, Miah M.H., Khandaker M.U., Islam M.A., *Selection of a compatible ETL and HTL for FA0.85Cs0.15Pb(I0.85Br0.15)3 ...*, RSC Adv. 13 (2023) 17130-17142, doi:10.1039/d3ra02170j | Table 2 p.17133: Cu2O (from Rai et al., Opt. Mater. 121 (2021) 111645); Table 1 p.17132: SnO2 thickness |
| S4 | Hossain M.K., Rubel M.H.K., Toki G.F.I., Alam I., Rahman M.F., Bencherif H., *Effect of various ETLs and HTLs on CsPbI3 PSCs: DFT, SCAPS-1D and wxAMPS*, ACS Omega 7 (2022) 43210-43230, doi:10.1021/acsomega.2c05912 | Table 1: SnO2 (refs 25 Raoui Sol. Energy 193 (2019) 948; 51 Noorasid Eng. J. 26 (2022) 1); Table 2: NiO (ref 61 Moulaoui, IRASET 2022, doi:10.1109/IRASET52964.2022.9737984), Cu2O (refs 25; 57 Wang, IEEE PVSC 2015); Table 3: interface defects. Journal PDF read (supplied by Amin): **T1 p.43211, T2 p.43212, T3 p.43214**. Values identical in the journal PDF, arXiv:2211.02968 and PMC HTML |
| S5 | Lin C. et al., *The Investigation of the Influence of a Cu2O Buffer Layer on HTLs in MAPbI3-Based PSCs*, Materials 15 (2022) 8142, doi:10.3390/ma15228142 | Text: FTO WF 4.4 eV; metal WFs; Cu2O VBM 5.37 eV; HTL/absorber Nit sweep 1e9-1e13 cm-2. (Table 1 is an image, not read) |
| S6 | Wu Y.-W., Wang C.-Y., Yang S.-H., *Exploration and Optimization of the Polymer-Modified NiOx HTL ...*, Nanomaterials 14 (2024) 1054, doi:10.3390/nano14121054 | Experimental NiOx films: Eg 3.73-3.80 eV, VB -5.20 to -5.31 eV, WF 3.99-4.08 eV, μh 1.1-1.6e-2 cm2/Vs; also an experimental NiOx **bilayer** (p-NiOx/o-NiOx) |
| S7 | Elsayed M.R.A. et al., *Synthesis and numerical simulation of formamidinium-based PSCs ... NIS-Egypt*, Sci. Rep. 13 (2023) 10115, doi:10.1038/s41598-023-37018-y | Table 3 p.11: bulk-defect model; Table 4 p.11: interface defect model; Table 5 p.12: Jeong 2021 J-V quoted |
| S8 | Work-function reference table (LibreTexts "B1: Workfunction Values", CRC-type data) | Metal WF ranges |
| S9 | Sajid S., Alzahmi S., Ben Salem I., Obaidat I.M., *Guidelines for Fabricating Highly Efficient PSCs with Cu2O as the HTM*, Nanomaterials 12 (2022) 3315, doi:10.3390/nano12193315 | Table 1: Cu2O and NiO (cross-check only, shows the spread) |
| S10 | Jeong J. et al., *Pseudo-halide anion engineering for α-FAPbI3 perovskite solar cells*, Nature 592 (2021) 381-385, doi:10.1038/s41586-021-03406-5 | High-efficiency experimental FAPbI3 cell (values quoted via S7; original not yet read) |

## 1. Layer parameters (baseline)

| Parameter | FTO | SnO2 (ETL) | FAPbI3 (absorber) | Cu2O (HTL-1) | NiOx (HTL-2) |
|---|---|---|---|---|---|
| Thickness (nm) | 300 [S1 p.4 T1, measured] | 70 [S3 p.17132 T1] | 550 [S1 p.4 T1, measured] | 50 ASSUMED (swept) | 50 ASSUMED (swept) |
| Eg (eV) | 3.5 [S1 p.4 T1] | 3.6 [S4 p.43211 T1] | 1.51 [S1 p.4 T1; S2 p.1893 T1] | 2.17 [S3 p.17133 T2] | 3.8 [S4 p.43212 T2] |
| χ (eV) | 4.0 [S1] | 4.0 [S4 p.43211 T1] | 4.0 [S1; S2] | 3.2 [S3 T2] | 1.46 [S4 p.43212 T2] |
| εr | 9 [S1] | 9 [S4 p.43211 T1] | 6.6 [S1; S2] | 7.11 [S3 T2] | 10.7 [S4 p.43212 T2] |
| Nc (cm-3) | 2e18 [S1] | 2.2e18 [S4 p.43211 T1] | 1.2e19 [S1; S2] | ⚠ see note 1: 2e19 [S4 p.43212 T2] recommended (S3 prints 2e17) | 2.8e19 [S4 p.43212 T2] |
| Nv (cm-3) | 1.8e19 [S1] | 1.8e19 [S4 p.43211 T1] | 2.9e18 [S1; S2] | 1.1e19 [S3 T2] | 1e19 [S4 p.43212 T2] |
| vth,n / vth,p (cm/s) | 1e7 / 1e7 [S1 T1] | 1e7 / 1e7 [S3 p.17132 T1] | 1e7 / 1e7 [S1; S2 p.1893] | 1e7 / 1e7 [S3 T2] | 1e7 ASSUMED (S4 gives none; every other source uses 1e7) |
| μn (cm2/Vs) | 20 [S1] | 100 [S4 p.43211 T1] | 2.7 [S1; S2] | 200 [S3 T2] | 12 [S4 p.43212 T2] |
| μp (cm2/Vs) | 10 [S1] | 25 [S4 p.43211 T1] | 1.8 [S1; S2] | 80 [S3 T2] ⚠ note 2 | 2.8 [S4 p.43212 T2] ⚠ note 3 |
| ND (cm-3) | 1e19 [S1] | 1e17 [S4 p.43211 T1] | 0 | 0 | 0 |
| NA (cm-3) | 0 | 0 | 1.9e15 [S1 T1] ⚠ note 4 | 1e18 [S3 T2] (swept) | 1e18 [S4 p.43212 T2] (swept) |
| Bulk Nt (cm-3) | 1e15 [S1] | 1e15 [S4 p.43211 T1] | 1e14 [S2 p.1893 T1] (validation run: 1.9e16 [S1]) | 1e15 [S3 T2] | 1e15 [S4 p.43212 T2] |
| Bulk defect model | neutral, single, Et 0.6 eV, σ 1e-15 cm2 [S7 p.11 T3, FTO column] | same model as FTO, ASSUMED | neutral, **Gaussian**, Et = mid-gap, Echar 0.1 eV [S1 p.10; S2 p.1898]; σn = σp = 1e-15 cm2 [S7 p.11 T3] | same model as FTO, ASSUMED | same model as FTO, ASSUMED |

Notes
1. **Cu2O Nc.** S3 (from Rai 2021) prints 2e17 cm-3. Nc = 2.51e19 (m*/m0)^1.5 gives m*e = 0.04 m0 for 2e17,
   far from the Cu2O electron mass (~0.9-1 m0); 2e19 (S4) gives 0.86 m0. Recommendation: 2e19, and run one
   check at 2e17 to show it changes nothing important (Cu2O CB is 0.8 eV above the absorber CB, so electrons
   rarely enter it). S9 uses 1.5e18 (a generic value it gives every HTL).
2. **Cu2O μp.** S4 prints 8600 cm2/Vs (single-crystal Hall value, not a thin film). Use 80 [S3]. S9 uses 90.
3. **NiOx μp.** SCAPS papers use 2.8 [S4]; measured solution NiOx films give 1.1-1.6e-2 cm2/Vs [S6].
   Keep 2.8 as baseline and add a mobility check at 1e-2 because the thesis is about transport in the HTL.
4. **FAPbI3 doping.** S1 uses p-type 1.9e15 (fit to a real device); S2 prints ND = NA = 1e16 (fully
   compensated, effectively intrinsic). Baseline 1.9e15 p-type [S1].
5. **Spread in other sources** (not used, for the thesis discussion): Cu2O εr 6.6 [S9] / 7.5 [S4] / 7.11 [S3];
   Cu2O χ 3.4, Eg 2.2 [S4]; NiO Eg 3.6, εr 11.2 [S9]; NiO χ 1.8, εr 11.75 (Islam et al., Nanoscale Adv. 7 (2025) 133, T1 p.136).

### Band-edge check (from the table above, vacuum = 0)

| Layer | CBM (eV) | VBM (eV) | Check against measurement |
|---|---|---|---|
| SnO2 | -4.00 | -7.60 | |
| FAPbI3 | -4.00 | -5.51 | |
| Cu2O | -3.20 | -5.37 | S5 text gives Cu2O VBM 5.37 eV ✓ |
| NiOx | -1.46 | -5.26 | S6 measured NiOx VB -5.20 to -5.31 eV ✓ |

Consequences the study will test:
- FAPbI3/Cu2O: ΔEv = 0.14 eV (holes go uphill-free), electron block ΔEc = 0.80 eV, interface gap
  Ec,abs - Ev,HTL = 1.37 eV.
- FAPbI3/NiOx (reverse order): ΔEv = 0.25 eV, electron block 2.54 eV, interface gap 1.26 eV, so a lower
  Voc ceiling when NiOx touches the absorber (LESSONS: Voc follows this gap).
- Cu2O to NiOx: VBM steps up by 0.11 eV toward the metal: a cascade for holes.
- Contact barrier for holes at the metal: φb ≈ VBM(last HTL) - WF. NiOx last: 5.26 - WF; Cu2O last: 5.37 - WF.
  Ag (4.26) gives ~1.0 eV, Au (5.1) ~0.16-0.27 eV.

### NiOx parameter set B (used where NiOx touches FAPbI3: NiOx single layer and NiOx/Cu2O)

| Parameter | Set A (baseline) | Set B | Source |
|---|---|---|---|
| Eg (eV) | 3.8 | 3.49 | A: [S4 p.43212 T2]; B: lowest measured NiO gap, Islam et al., Nanoscale Adv. 7 (2025) 133, T1 p.136 |
| χ (eV) | 1.46 | 1.77 | B chosen so that VBM = χ + Eg = 5.26 eV (same as A; UPS 5.20-5.31 eV [S6]) |
| all other NiOx values | as in table 1 | same | |
| Why | | Set A stops before Voc whenever NiOx touches FAPbI3 (also with adaptive mesh, revision AB runs); set A = set B to 4 significant digits for Cu2O/NiOx at 12 WF points | |

## 2. Interfaces (SCAPS interface defects)

| Interface | Type | Et | Distribution | σn / σp (cm2) | Nit baseline (cm-2) | Sweep (cm-2) | Source |
|---|---|---|---|---|---|---|---|
| SnO2/FAPbI3 | neutral | 0.6 eV above Ev | single | 1e-17 / 1e-18 | 1e10 | 1e9-1e14 | type, σ, Nit: [S4 p.43214 T3]; Et: [S7 p.11 T4] |
| FAPbI3/Cu2O | neutral | 0.6 eV above Ev | single | 1e-18 / 1e-19 | 1e10 | 1e9-1e14 | [S4 p.43214 T3]; Et [S7 T4]; sweep range extends [S5] 1e9-1e13 |
| Cu2O/NiOx | neutral | **mid-gap of the interface gap** (SCAPS reference 9, Et = 0; NiOx VBM to Cu2O CBM = 2.06 eV) | single | 1e-18 / 1e-19 | 1e10 | 1e9-1e14 | **ASSUMED** (no published value). Revision: Nit 1e10/1e12/1e14 x Et 0.1-1.9 eV above NiOx VBM x σ 1e-19-1e-15: no effect (Tab18) |
| NiOx/Metal | - | - | - | - | - | - | SCAPS cannot put interface defects on a metal contact (LESSONS): modelled with back-contact Sn (electrons), swept 1e1-1e7 cm/s, Sp = 1e7 cm/s. **ASSUMED method** |

⚠ Unit typos seen: S7 Table 4 and S2 p.1902 print interface densities in "cm-3"; they are areal (cm-2).
S4 Table 3 gives "above VB maximum" without a number; 0.6 eV is taken from S7.

## 3. Contacts and run conditions

| Item | Value | Source |
|---|---|---|
| Front contact (FTO) WF | 4.4 eV | [S1 p.4; S5 text] |
| Back contact WF, baseline | 5.1 eV (Au) | [S1 p.4; S5] |
| Back contact WF sweep | 4.0 to 5.6 eV, step 0.1 eV (17 points) | range covers the metals below |
| Named metals on plots | Al 4.06-4.26, Ag 4.26-4.74, Ti 4.33, Cr 4.5, Cu 4.53-5.10, Au 5.1-5.47, Ni 5.04-5.35, Pt 5.12-5.93 | [S8]; S5 uses Cr 4.5, Cu 4.65, Ag 4.7, Au 5.1, Ni 5.15, Pt 5.65 |
| Contact Sn, Sp | 1e7 cm/s (thermal limit) except the back-contact Sn sweep above | ASSUMED (SCAPS default) |
| Illumination / T | AM1.5G, 1000 W/m2, 300 K | [S1 p.4; S2 p.1893] |
| Rs / Rsh | **not applied** in any SCAPS run (series 0, shunt infinite) | stated as a limitation in chapter 4 |
| Absorption | SCAPS sqrt model α = A(hν-Eg)^0.5, A = 1e5 cm-1 eV-1/2, all layers | [S7, "105" printed for 1e5 ⚠]. ASSUMED for Cu2O/NiOx; a measured FAPbI3 α file would be better if Amin has one |

## 4. Sweeps (objective numbers are Amin's)

| Obj. | Sweep | Range |
|---|---|---|
| 1 | Cu2O only, NiOx only, Cu2O/NiOx (same total thickness 100 nm) | x WF 4.0-5.6 |
| 2 | Order FAPbI3/Cu2O/NiOx vs FAPbI3/NiOx/Cu2O | x WF 4.0-5.6 |
| 3, 7 | Back-contact WF | 4.0-5.6 eV, step 0.1 |
| 4 | Cu2O and NiOx thickness (2D map) | 10, 20, 30, 50, 75, 100, 150, 200 nm each |
| 5 | NA of Cu2O and NiOx (2D map) | 1e14-1e20 cm-3, one point per decade |
| 6 | Nit at FAPbI3/Cu2O, Cu2O/NiOx; back-contact Sn | 1e9-1e14 cm-2; Sn 1e1-1e7 cm/s |
| checks | Cu2O Nc 2e17 vs 2e19; NiOx μp 2.8 vs 1e-2 | one run each |

## 5. Validation (before the study)

**V1, recommended:** reproduce the experimental FAPbI3 cell of S1: FTO 300 / TiO2 100 / BaTiO3 300 /
FAPbI3 550 / spiro-OMeTAD 500 nm / Au, with all values of S1 Table 1 p.4 (FAPbI3 Nt 1.9e16, NA 1.9e15),
FTO 4.4 eV, Au 5.1 eV, Rs 1 Ω·cm2. Targets [S1 p.5 T2]: experiment Voc 0.93 V, Jsc 20.44 mA/cm2,
FF 57.62 %, PCE 11.00 %; S1's own simulation 0.94 V, 20.80, 54.29 %, 10.72 %.
Why: the only source found where one readable table gives every layer of a measured FAPbI3 device and its
SCAPS fit. Limits: S1 does not give interface-defect numbers (only "neutral and single"), so interfaces are
off in V1; the ETL is TiO2, not SnO2.

**V2, optional sanity check:** the 25.6 % FAPbI3 cell of S10 (Jeong 2021): Voc 1.189 V, Jsc 26.35 mA/cm2,
FF 81.70 %, PCE 25.59 % as quoted in S7 p.12 Table 5. Must be confirmed from the Jeong paper itself before
it is used in the thesis.

## 6. Open items

- S4: fully confirmed in the journal PDF (pages above).
- Confirm S10 J-V values in the original paper.
- If Amin can get Rai et al. Opt. Mater. 121 (2021) 111645, check whether its Cu2O Nc is 2.02e17 or 2.02e19.

## 7. Revision runs (2026-12-17, make_revision.py / make_revision2.py, outputs CN_Z_*)

| Block | Change from baseline | Runs | Result table |
|---|---|---|---|
| OPT | front reflection 0/5/10 % (front transmission filter 1, 0.95, 0.90) x back-contact reflection 0 / 0.9; validation cell Rf 0-20 % | 76 | Tab16 |
| AB | NiOx set A for N and NC, adaptive mesh, WF 4.4-5.6 | 26 | Tab17 |
| IFX | Cu2O/NiOx Nit 1e10/1e12/1e14 cm-2, Et 0.1-1.9 eV (6 levels), σ 1e-19-1e-15 cm2 | 108 | Tab18 |
| SEN | μp Cu2O 1/10/200; μp NiOx 0.01/0.1/10; χ NiOx ±0.2 eV; Nit SnO2/FAPbI3 1e12/1e14; Nt absorber for N, NC | 76 | Tab19 |
| MC | Latin hypercube, 40 samples, seed 20261215 (revision_mc_samples.csv): Nt 1e13-1e15, μp Cu2O 1-200, μp NiOx 1e-2-10, NA Cu2O 1e16-1e19, NA NiOx 1e16-1e20, Δχ NiOx ±0.2, Nit abs/HTL and HTL/HTL 1e9-1e12, back Sn 1e3-1e7 | 320 | Tab20, Tab21 |
| TUN | tunnelling to back contact + intraband at all interfaces, mass 1 and 0.5 | 200 | **no result**: SCAPS 3.3.06 stopped at the first tunnelling run in both attempts |
