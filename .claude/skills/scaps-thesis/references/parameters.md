# Parameter sourcing

## Procedure
1. List every layer: TCO, ETL, absorber, buffer(s), HTL, contacts, bulk defects, interface defects, optics.
2. For each number record: value, unit, paper (authors, journal, year, DOI), table/page. Put it in
   an xlsx template (see `thesis_MAGeI3/rerun/Rerun_parameters_template.xlsx`).
3. Open the paper's table (image or PDF page) and re-read each value. Check unit typos against
   physical sense (doping 1e9 m-3 is nonsense -> cm-3).
4. If a material has no column in the chosen source, find a dedicated paper for it. Never borrow.
5. Unknowns (defect cross-sections, contact recombination, absorption constant) -> state as
   assumptions in Chapter 3/4 methods and test sensitivity.
6. Chapter 3 tables must equal the tables actually used in Chapter 4 - remind the user to sync.

## Verified values used for MAGeI3 (n-i-p, light from ITO)
| Layer | Eg | chi | eps | Nc | Nv | mun/mup | doping | source |
|---|---|---|---|---|---|---|---|---|
| MAGeI3 | 1.9 | 3.98 | 10 | 1e16 | 1e15 | 16.2/10.1 | ND=NA=1e9 | [65] Bhattarai & Das, Sol. Energy 217 (2021) T1 |
| Spiro | 3.0 | 2.45 | 3 | 1e19 | 1e19 | 2e-4 | NA 2e18 | [65] T1 |
| ITO | 3.5 | 4.0 | 9 | 2.2e18 | 1.8e19 | 20/10 | ND 2e19 | [66] Hima & Lakhdar, Opt. Mater. 99 (2020) 109607 T1 |
| NiOx | 3.8 | 1.46 | 10.7 | 2.8e19 | 1e19 | 12/2.8 | NA 1e18 | [66] T1 |
| TiO2 | 3.26 | 4.2 | 9 | 2.2e18 | 1.8e18 | 20/10 | ND 5e16 | [63] Stanic, Materials 15 (2022) 7310 |
| WOx | 3.15 | 4.55 | 10 | 4.2e18 | 9e18 | 20/10 | ND 1e19 | [74] Coatings 13 (2023) 1436 |
Interfaces: [70] (see LESSONS). Back contact Au 5.1 eV; front flat-band; sqrt absorption A=1e5.

## Good habits
- Prefer one or two consistent source papers per device over picking from ten papers.
- Record DOI for every new reference and give the user the full reference text for the bibliography.
