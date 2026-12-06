# Analysis toolkit for the chapter

Always explain a trend with a mechanism plus a number, not only "efficiency increased".

- **Interface gap**: q Voc < Eg,IF = Ec,abs - Ev,HTL (and Ec,ETL - Ev,abs on the other side).
  Compare Voc deficits between structures with it.
- **Band offsets**: CBO = chi_abs - chi_ETL, VBO = (chi_HTL+Eg_HTL) - (chi_abs+Eg_abs).
  Small spike (0-0.3 eV) usually fine; cliff -> Voc loss; large spike -> FF/Jsc blocking, convergence failures.
- **Interface recombination velocity**: S = sigma * v_th * N_it (1e-19 * 1e7 * 1e15 = 1e3 cm/s).
- **Field/screening width**: W = sqrt(2 eps0 epsr Vbi / (q Nt+)); thickness optimum ~ W; Jsc drop with Nt.
- **Vbi** from work-function difference of contacts (e.g. ITO ~3.94 vs Au 5.1 -> ~1.15 V).
- **Schottky barrier at back contact**: phi_B,p = (chi+Eg)_HTL - WF_metal; higher HTL doping thins the
  barrier (tunnelling/ width ~ sqrt(2 eps phi / qNA)). Low-WF metals -> S-shaped J-V, FF loss.
- **Temperature**: Voc falls ~linearly; extrapolating Voc(T->0) gives activation energy Ea.
  Ea ~ Eg -> bulk SRH dominated; Ea < Eg -> interface dominated.
- **Ideality factor** from Voc vs ln(light intensity): n ~1 radiative/interface-free, ~2 SRH bulk.
- **C-V / Mott-Schottky**: only valid if the absorber is not fully depleted; compare C-V width with thickness.
- **EQE**: blue loss -> front layers/ETL absorption; red loss -> thickness/diffusion length.
- **Validation gap**: if Voc/FF match the reference but Jsc does not, attribute to optics (absorption model), say so.
- **Comparison with literature**: put own numbers next to the cited papers' numbers in a table and
  explain differences by parameter choices (interface defects, absorption model).
- **Limitations**: 1D, steady state, no ions/hysteresis/degradation, absorption model, assumed defects.
