# SCAPS study plan: Cu2O/NiOx bilayer HTL, FAPbI3, low-WF back contact

Generator: `make_study.py` -> `package/` (412 .def, `CN_study.script`, 1773 runs, `run_manifest.csv`).
Parser: `parse_results.py <unzipped CN_results> <out>` -> `run_status.csv`, `summary_iv.csv`, `curves/`.
Parameters: `../scaps-thesis/references/params_FAPbI3_Cu2O_NiOx.md`.

Structures (HTL from absorber to metal): 0 = none, C = Cu2O 100, N = NiOx 100, CN = Cu2O 50/NiOx 50 (main),
NC = NiOx 50/Cu2O 50 (reverse). NiOx set A = sourced (Eg 3.8, chi 1.46). Set B = same VBM 5.26 eV with the
lowest measured Eg 3.49 (chi 1.77): fallback because set A next to FAPbI3 stopped at 0.76 V in the
13-11-2026 feasibility test (2.54 eV conduction-band spike). Report A where it converges; B is labelled.

| Study | Runs | Objective (Amin's numbering) | Main output for the chapter |
|---|---|---|---|
| V | 2 | validation | J-V + QE vs Stanic 2022 (Voc 0.93, FF 57.62) |
| WF | 136 | 1, 2, 3, 7 | PCE/FF/Voc vs WF for all structures; WF window (PCE >= 95 % of max) |
| T, TS | 382 | 4 | Cu2O x NiOx thickness maps at WF 4.5 / 5.1; single-layer thickness |
| TR | 90 | 4 (ratio) | ratio at fixed 100 nm x WF |
| NA | 262 | 5 | NA(Cu2O) x NA(NiOx) maps at WF 4.5 / 5.1 |
| NW | 476 | 5 + 7 | NA of metal-side layer x WF: doping-assisted tolerance (barrier thinning) |
| IF, IFW, IFE | 201 | 6 | Nit at FAPbI3/HTL, Cu2O/NiOx, back-contact Sn; Nit x WF; SnO2/FAPbI3 reference |
| LI | 70 | diagnostics | ideality factor from Voc vs ln(I) |
| TT | 70 | diagnostics | Voc(T) -> activation energy (interface vs bulk) |
| NT, CHI, SEN | 46 | robustness | absorber Nt; NiOx chi (spike height); Cu2O Nc 2e17; NiOx mu_p 1e-2 |
| QE, CV, EB | 38 | diagnostics | EQE, Mott-Schottky / Vbi (absorber fully depleted: W ~ 620 nm > 550 nm), bands |

Mechanism columns in every J-V file (used by the parser at MPP and Voc): Jbulk, Jifr (interface
recombination), Jminor_left (electrons lost to the back metal), Jminor_right. Feasibility data already show
Jminor_left at MPP ~4e-3 mA/cm2 for Cu2O alone vs ~6e-8 for Cu2O/NiOx: the NiOx electron block.

Limits to state in the text: 1D steady state, no ions/hysteresis, sqrt absorption model, Rs/Rsh not applied,
Cu2O/NiOx interface defect assumed, Eg(T) constant in the temperature study.
