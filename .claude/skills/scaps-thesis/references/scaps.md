# SCAPS-1D practice (version 3.3.06)

## Repo tools
- `thesis_MAGeI3/scaps/make_def.py`: `layer_block(L)`, `defect_block`, `interface_block(name, rec)`,
  `make_def(...)`; globals `IF_SIGMA_CM2`, `IF_DIST` ("single"/"gauss").
- `thesis_MAGeI3/sim/dd1d.py`: `Layer`, `defect` containers (only used as parameter objects).
- Examples: `thesis_MAGeI3/rerun/full/make_full.py` (101-run full script), `scaps/make_validation.py`,
  `fa_test/make_fa_test.py` (structure variants x work function), `rerun/full/to_csv_v2.py` (parser).

## .def files
- CRLF line endings, ASCII, SI units inside the .def (m-3, m2, m/s).
- Layer order is back contact (left) -> front contact (right); illumination from the right
  ("illuminated from : right"); "voltage V applied to : -1" (left contact).
- Front contact: flat-band. Back contact: fixed work function (Fi_m) when studying contact barriers.
- Header lines start with ">" and may carry a free description.

## Scripts
```
set errorhandling.overwritefile
clear all
clear actions
action light
action workingpoint.temperature 300
action iv.doiv
action iv.startv 0
action iv.stopv 1.3
action iv.increment 0.01
action iv.stopaftervoc 1
load definitionfile X.def
set layer2.thickness 0.3          (um)
set layer2.defect1.ntotal 1E16    (cm-3 in script commands)
set layer3.na 1E19 / .nd / .chi / .epsilon
calculate singleshot
save results.iv PREFIX_tag.iv
```
- Also: `action qe.doqe/startlambda/stoplambda/increment`, `action cv.*`,
  `action workingpoint.frequency`, `save results.qe`, `save results.cv`.
- Use a unique prefix per study (MG_F_, MG_W3_, ...) so COLLECT bats can find files.
- Every run: clear actions -> actions -> load def -> set -> calculate -> save. Reload the def per run.
- Light-intensity sweeps (ideality factor) and temperature sweeps are possible in scripts.

## Running on the user's PC
- INSTALL bat: find scaps*.exe, write scaps_path.txt, copy .def to `def\` and scripts to `script\`.
- SCAPS: Run as administrator -> Script set-up -> load script -> Execute script.
- COLLECT bat: search SCAPS folder and %LOCALAPPDATA%\VirtualStore for the prefixes, keep newest
  copy of each name, Compress-Archive to one zip next to the bat.
- Long scripts take hours: no sleep; it can be checked by counting output files.

## Checking outputs
- SCAPS appends; use the last "Single shot simulation #" block. Run number must equal position in
  the script, otherwise the run failed and the file is a stale copy.
- Empty file (only header) -> did not converge.
- Voc "extrapolated" and > Eg/q -> drop Voc/FF. Run stopped before Voc -> keep only Jsc if sensible.
- Keep a `run_status.csv` listing ok/failed/artefact for every run and mention counts in the text.
