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
