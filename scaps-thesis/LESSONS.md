# Lessons log (append-only, newest at bottom; newer entries override older ones)

## 2026-11 / 2026-12 (MAGeI3 thesis, FAPbI3 topics)
- [params] Thesis Chapter 3 tables did not match their cited papers; the "WOx" column was MoOx values. Always rebuild tables from the papers and verify each number from the table image.
- [params] Ref [70] El Arfaoui J. Opt. 53 (2024) 4452: interface defects neutral, Gaussian, Et 0.6 eV, Echar 0.1 eV, sigma 1e-19 cm2, N 1e15 cm-2 (paper prints "cm3" - typo).
- [params] Bhattarai & Das 2021 Table 1 prints MAGeI3 doping in m-3 - typo, it is cm-3.
- [scaps] A failed run is silent: SCAPS re-saves the previous result. Detect it by "Single shot simulation #" != run position in script.
- [scaps] Voc extrapolated above Eg/q (e.g. >1.9 V for Eg 1.9) is an artefact: keep PCE, drop Voc and FF.
- [scaps] WOx with chi 4.55 next to an absorber with chi 3.98 never converged at any doping (12 runs empty). Large spike/cliff offsets can make SCAPS fail - add a chi sweep to show the trend instead.
- [scaps] Without admin rights SCAPS writes into %LOCALAPPDATA%\VirtualStore - COLLECT bat must search there too.
- [scaps] Interfaces between the last layer and a metal contact cannot carry interface defects; model them with contact Sn/Sp.
- [tooling] Python text mode turns CRLF into \n: parse SCAPS outputs with splitlines(), not split('\r\n').
- [tooling] Google Drive connector download limit 10 MB: ask the user to split bigger zips.
- [physics] Voc limited by the HTL-side interface gap Eg,IF = Ec,abs - Ev,HTL (Spiro 1.47 eV -> Voc 1.29 V; NiOx 1.28 eV -> 1.12 V).
- [physics] Optimum absorber thickness of a nearly intrinsic absorber follows the field/screening width W = sqrt(2 eps0 epsr Vbi / (q Nt+)): ~357 nm at Nt 1e16 -> optimum 300 nm.
- [physics] Fully depleted absorber (C-V width > thickness): Mott-Schottky doping extraction is not valid - say so.
- [writing] B Titr in LibreOffice PDF lacks some glyphs; for PDF preview swap to B Nazanin in a temp copy.
- [writing] English digits leak into equations; convert except subscript labels. Use non-breaking hyphens in "J-V".
- [writing] A "comparison with previous studies" section, a limitations list, and a key-results table at the end raise chapter quality.
- [topics] SCAPS is steady-state: it cannot simulate stability/degradation. Use "high-temperature behaviour / temperature coefficient" instead.
- [topics] Saturated SCAPS topics (ETL/HTL comparisons, Cs2AgBiBr6 with many HTLs) need a diagnostic angle (activation energy, ideality factor vs light intensity, band-tail loss breakdown, offset windows) to be defensible.
- [user] User got angry at multiple separate runs and at misnumbered topics. One script; follow their numbering exactly.

## 2026-12-06 (Cu2O/NiOx bilayer HTL, FAPbI3, low-WF back contact)
- [params] Table for this topic: references/params_FAPbI3_Cu2O_NiOx.md (sources S1-S10, every cell tagged with page/table or ASSUMED).
- [params] Cu2O Nc 2e17 cm-3 (Rahman RSC Adv 2023 T2, from Rai 2021) implies m*e = 0.04 m0 - not physical; use 2e19 (Hossain ACS Omega 2022). Check any Nc/Nv with Nc = 2.51e19 (m*/m0)^1.5.
- [params] Cu2O hole mobility 8600 cm2/Vs in some SCAPS tables is a single-crystal Hall value; thin films use ~80.
- [params] Interface densities printed in "cm-3" (Elsayed Sci Rep 2023 T4, Noman RSC Adv 2023 p.1902) are areal: cm-2.
- [params] NiOx chi 1.46 + Eg 3.8 gives VBM 5.26 eV, matching UPS VB -5.20 to -5.31 eV (Wu Nanomaterials 2024); Cu2O chi 3.2 + Eg 2.17 gives 5.37 eV (Lin Materials 2022 text).
- [tooling] MDPI table images and PMC reference lists are often unreadable through web fetch; RSC "articlepdf" PDFs and the irb.hr repository PDF of Stanic 2022 were readable with page numbers. Direct curl to publishers is blocked by the proxy.

## 2026-12-06 (Cu2O/NiOx study package)
- [scaps] SCAPS appends every earlier single-shot block to each saved file (file k holds k blocks): for big scripts put "clear all" + "set errorhandling.overwritefile" before every run, and detect failures by def-name mismatch or a block identical to the previous run (parse_results.py).
- [scaps] NiOx (chi 1.46, Eg 3.8) touching FAPbI3 (chi 4.0) stops the J-V at 0.76 V at every WF (13-11-2026 test): 2.54 eV CB spike. Keep a VBM-preserving fallback set (Eg 3.49, chi 1.77) and a chi sweep.
- [scaps] Script commands proven on Amin's SCAPS 3.3.06: set layerN.thickness (um) / .na / .nd / .chi / .epsilon / .defect1.ntotal, action light/dark, iv.*, qe.*, cv.*, workingpoint.temperature/frequency. Contact WF, interface Nit, contact Sn and light intensity are changed through separate .def files (front-contact transmission filter = light intensity).
- [physics] Jminor_left column of the .iv file = electrons lost to the back metal; Cu2O alone ~4e-3 vs Cu2O/NiOx ~6e-8 mA/cm2 at MPP: direct evidence of the NiOx electron block.
- [tooling] Previous SCAPS work (MAGeI3, FA feasibility test with real outputs) lives on branch claude/gifted-goodall-abcy6l, incl. .claude/skills/scaps-thesis/references.
- [tooling] INSTALL bat copying into C:\Program Files (x86)\Scaps3306 fails with "Access denied" unless elevated: bat must self-elevate (net session check + Start-Process -Verb RunAs) and exit with an error when the copied-file count is short (2026-12-06, 0 of 412 copied).
- [tooling] Stopping a SCAPS script and re-executing it starts from run 1. 4_RESUME.bat (resume.ps1) rebuilds CN_resume.script with only runs whose output file is missing; keep it in every package. Amin's PC: ~8.5 s per run.

## 2026-12-13 (Cu2O/NiOx results)
- QE run of the HTL-free structure at low WF hung SCAPS and blocked every later QE/CV/EB run: put QE/CV/EB last in a script, and risky QE last of all.
- All 280 K runs failed to converge; keep T >= 300 K unless needed.
- The same .def can fail once and pass once: convergence is fragile; retry failures with iv.increment 0.02 in a separate rerun script.
- Voc–ln(I) slope below 1 kT/q in barrier-limited (low-WF) cases is not an ideality factor: do not report it.
- Heatmaps: one colour scale per panel when values differ a lot, otherwise one panel looks uniform.
- 2026-12-13: retrying 165 failed J-V runs with iv.increment 0.02 recovered none: treat them as true non-convergence, do not retry again.
- QE: works in the validation def but returned an empty table for low-WF (4.5 eV) cells and SCAPS hung on the next run, twice. Put QE of high-WF cells first, low-WF QE at the very end of a separate script.
- C-V at low WF: reverse-bias branch fails (file starts at +0.05 V). Fully depleted absorber -> flat 1/C^2, no reliable Vbi.
- 2026-12-13: QE also failed at WF 5.1 for CN defs (empty table, then SCAPS hung) - 3rd time. QE works only with the validation def (no interface-defect blocks). Do not put QE in a long script with these defs.
- 2026-12-13 final pass: adaptive mesh ('recalculate mesh : 1' in the .def) recovered 41 of 172 points; downward sweep (startv 1.4, stopv 0) works and gives the same PCE (cross-check), Voc can differ on S-shaped curves -> prefer the upward sweep. 'save results.eb' WORKS (dark 0 V, Ev/Ec vs EF). For barrier-limited cells, try adaptive mesh first.

## 2026-12-13 (Cu2O/NiOx chapter 4)
- [physics] Back-contact FF threshold follows thermionic-emission-diffusion (Crowell-Sze): phi_b,c ~ kT ln(q Nv v_eff / J_mpp), v_eff = vR vD/(vR+vD), vD = mu_p E_m. NiOx (mu 2.8) 0.47 eV, Cu2O (mu 80) 0.52 eV; SCAPS onset 0.45-0.5 eV. Also explains why NA helps a low-mobility contact layer more (tunnelling was off).
- [physics] Metal-side HTL has two independent roles: hole barrier (VBM - WF) sets FF; its conduction band (electron block) keeps Voc. Contact-limited Voc shows Voc slope ~1 V/eV vs WF and Ea << Eg (Ea ~ phi_b).
- [physics] A chi sweep with fixed Eg also moves the VBM; explain FF loss by the hole barrier, not by a vanished electron spike (README_results_fa claim for chi 2.1 was wrong).
- [physics] SCAPS barrier width/field at contact matches w = sqrt(2 eps V_b/(q NA)) within ~10 %: good analytic check for the text.
- [scaps] The CN scripts never set Rs/Rsh (clear all): do not write "Rs 1 ohm cm2" from the parameter table; state Rs/Rsh not applied.
- [writing] Persian panel labels: Pillow has raqm here; draw raw text with direction='rtl' and FreeSerif. Pre-reshaping with arabic_reshaper+bidi double-shapes and breaks "الف".
- [writing] Chapter of ~8500 words + 14 figures + 14 tables = ~32 pages incl. title and refs (user target 30 +-5).
- [tooling] api.crossref.org blocked from shell and WebFetch; PMC and RSC article HTML via WebFetch work for checking references.

- 2026-12-13 (ch4 review): the Persian digit converter `_fa_fix` turns "digit/digit" into a decimal ٫ (e.g. 10/90 -> ۱۰٫۹۰, ^{1/2} -> ^{۱٫۲}).
  In prose never write digit/digit: use ^{0.5}, "a ÷ b", or "Cu₂O 10 و NiOₓ 10 نانومتر". Also "ln10" mixes digits: write ln(10).
  Scan the built docx for [۰-۹]٫[۰-۹]+٫[۰-۹] before delivery. Check generator for real interface-defect level (Cu2O/NiOx was mid-gap, not 0.6 eV).

- 2026-12-13 (ch4 RTL fix): LibreOffice breaks lines right after "(" when the next text is Latin or a number (script/portion
  change), even with WJ/NBSP; NBSP between a Persian digit and a Latin unit even splits "e|V". Don't fight it: print the PDF
  from HTML with Chromium (build_ch4_html.py + print_pdf.js, Latin islands as `unicode-bidi:isolate` spans, nowrap if short).
  Word file: LRM after each Latin island, number+unit grouped with LRM, Persian comma preceded by RLM, all-Latin (...) groups
  as one LTR island, brackets of mixed Latin/Persian groups drawn inside the island. No B Nazanin here: PDF uses Noto Naskh Arabic.
  Amin wants no half-spaces (ZWNJ -> space; NBSP in the PDF so "می شود" never splits). Write "C^{−2}", never "1/C²".
- 2026-12-17 (Cu2O/NiOx revision): SCAPS 3.3.06 stops (no output, script dies) at the FIRST run with "Tunneling to contact: 1" + "Intraband tunneling : 1" - twice. Put tunnelling runs LAST in any script; report as limitation if they fail.
- Cu2O/NiOx interface defect (any Nit 1e10-1e14, Et 0.1-1.9 eV, sigma 1e-19-1e-15) changes PCE <= 0.008 %: no electrons behind the Cu2O CB barrier.
- Bilayer advantage at low WF needs NiOx mu_p >~1 and NiOx VBM shallower than Cu2O: chi(NiOx) -0.2 eV at WF 4.5 = base at WF 4.7 exactly (phi_b = Ev - Phi_m check).
- Reviewer-proof chapter: give before/after table, change list with pages, not-fixable list; MC (Latin hypercube, same samples for all structures) is cheap in SCAPS via one .def per sample.
