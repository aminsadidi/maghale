# Choosing and upgrading SCAPS thesis topics

Checklist for a topic:
1. Can every objective be computed by SCAPS (steady-state 1D)? Remove stability/degradation/ion
   migration claims; replace with temperature behaviour, temperature coefficient.
2. Is it saturated (simple ETL/HTL comparisons, popular lead-free absorbers)? Add a diagnostic or
   design-rule angle: 2D offset maps, defect-tolerance windows, activation energy, ideality factor vs
   light intensity, band-tail (Urbach) and deep-defect loss breakdown, contact work-function tolerance.
3. Is there an experimental cell to validate against?
4. Are parameters available from 1-2 consistent papers?
5. Do two topics of the same group overlap? Write the boundary explicitly (e.g. back contact vs band offsets).
6. Run a small feasibility script (like `fa_test/`) before the proposal is registered.

Topic ideas already prepared (Dec 2026): Cu2O/NiOx bilayer HTL in FAPbI3 with low-WF back contact
(feasibility done, `fa_test/`); ETL in FA0.85MA0.15PbI3 (easy: ETL comparison + temperature;
hard: recombination-mechanism diagnostic map with Ea, ideality factor, temperature coefficient);
band-offset window SnO2/FAPbI3 and FAPbI3/NiOx; Cs2AgBiBr6 with polymer HTLs (easy: HTL comparison
with real absorption; hard: band-tail/disorder voltage-loss breakdown).
