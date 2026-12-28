---
name: maghale-rules
description: Standing rules, preferences and supervisor decisions for the maghale project (gold-nanorod antenna + quantum emitter at 1550 nm, Tamm-plasmon study, Persian thesis, reports, defense deck, lab runs). Read it before any work on simulation, modelling, reports, thesis or article writing in this repository. It updates itself - whenever the user states a new rule, preference, correction or decision about writing or simulation, add it here (see "Self-update protocol").
---

# maghale project rules (self-updating)

This file is the project's memory. It holds everything the users and the supervisor have asked to be respected. **Read all of it before working.** When a rule here conflicts with a generic habit, this file wins. When the user says something new that conflicts with a rule here, the user's newest instruction wins: update the rule (do not keep both).

## Self-update protocol (do this every time, without being asked)

1. **When to update.** The user (or the supervisor through the user) states anything that should hold beyond the current message. Examples: a writing or formatting preference, a physics or modelling decision, a parameter value, a correction of a mistake, a "from now on", a "never do X", how reports or answers should look, and which structures or cases to simulate. One-off requests ("make this plot") are not rules. The decision behind them ("always label curves in English") is.
2. **How.** Add one short line to the right section below, in English, with the date: `- (YYYY-MM-DD) rule ...`. If it replaces an older line, edit or delete the old line instead of adding a contradicting one. If no section fits, add a new `##` section.
3. **Then:** commit with the message `maghale-rules: <what changed>` and the session's attribution footer, then push to the working branch. Mention the update in one line in the reply (in Persian), e.g. «این نکته در اسکیل قوانین پروژه ذخیره شد.»
4. **Keep it lean.** One line per rule. Put details in the project files and link to them here (paths).

## 1. People, language, communication

- Users: Amin Hossain Sadidi and Seyed Mohammad Parsa Molaei Tabari (physics undergraduates, University of Isfahan). Supervisor: Dr. Malek Bagheri Harouni (they say «استاد»). Collaborator: Prof. Giuseppe M. Paternò (Tamm-plasmon study).
- **Always reply in Persian.** When the user says they do not understand, explain in the simplest possible terms: which computer, which folder, what to type, what to send back.
- (2026-11-22) **RTL/LTR in replies:** keep Persian prose right-to-left. Put every equation, code line or formula in its own LTR block (code block in chat; `.eq` block in HTML). Avoid starting a Persian line with a Latin token. In HTML, isolate inline symbols (`<span class="m">` / `unicode-bidi:isolate`).
- When asked to plan, give a step-by-step plan and then carry it out step by step without waiting, unless told otherwise.
- (2026-11-22) **When the user says to finalize the model first or not to compute yet, do not start computations.** Prepare the model or documents and wait for an explicit go («هر موقع گفته شد محاسبات را انجام بده»).
- Be honest: report failures, limitations and uncertain interpretations explicitly. Mark interpretations as proposed, not proven.
- The users' email and personal details are private: never send them to external services.

## 2. Reports for the supervisor (HTML / PDF)

- Deliver reports as a **self-contained HTML** (images embedded as base64) **plus a PDF**, built with the project's `build.py` (`isi/report/build.py`, `tamm/report/build.py`: `{{IMG:name}}` placeholders, headless Chromium). Send both with SendUserFile, commit and push.
- (2026-11-15) Reports for the supervisor must be **very detailed and step by step**: geometry, model, formulas, every number and how it was obtained, method, mechanism, validation. The supervisor must be able to verify every computation. Do not rush.
- (2026-11-22) **Every figure is explained curve by curve:** what each curve or marker is, for which conditions (geometry, position, orientation, mesh, pulse, γ*), and how to read it. Include a table of the simulation conditions.
- Persian reports to be presented in person: give a one-minute summary, a key sentence to say, "how to explain" boxes, limitations stated before the supervisor asks, likely supervisor questions with short answers, and a glossary.
- (2026-11-22) **Plot labels inside figures are in English.** Matplotlib breaks Persian shaping and bidi. Explanations go in Persian in the HTML captions and text.
- Dates in Persian documents use the Persian calendar (e.g. آذر ۱۴۰۵).
- (2026-11-21) English reports for Prof. Paternò are sent only after the supervisor approves them.

## 3. Thesis / Persian article (see also the `persian-thesis-pdf` skill)

- Output: Overleaf code (XeLaTeX + xepersian) plus a PDF preview plus an Overleaf zip. Font **Yas**. Text a little larger and line spacing a little wider than usual, but not bold.
- Add content inside the existing chapters and sections. Do not add new headings unless asked, and keep the text coherent. New references are allowed.
- After every edit, review the text as an examiner would (scientific and writing errors, vague passages) and fix what you are sure of.
- Supervisor's terminology (use these words): سامانه، بسامد، مانند، اتلاف، نظریه، موضعی، روش، ویژگی، تحریک، فروافت، دیک.
- Physics corrections already made (keep them): absorption of gold below ~520 nm comes from **interband** (5d→6sp) transitions, not intraband. The CFL cost grows polynomially (~Δx⁻⁴), not exponentially. The ellipsoid depolarisation factor L_i is only an approximation for a capped cylinder. In the Lumerical runs the rod axis is **z**. Transverse/longitudinal ratios must match the numbers quoted.
- A gold nanosphere is compared with the nanorod under fair conditions (equal volume) throughout the text.

## 3b. Journal articles (English)
- (2026-11-30) The supervisor approved an article on the single rod + dimer in the style of the reports / his 2017 Plasmonics paper; trimer is a later article. Draft: `isi/paper3/main.tex` (isi/paper and isi/paper2 are older, different manuscripts: never overwrite them).
- (2026-11-30) **Write articles in a natural, human style**: plain first-person plural, concrete numbers, varied sentences, modest claims, no buzzwords or AI-typical phrasing.
- (2026-11-30) State Claude's role honestly: an Acknowledgements line (simulation/analysis code written by Claude, Anthropic, run and checked by the authors) plus a "Declaration of generative AI use" (code and help with drafting). AI is never listed as an author.

- (2026-12-03) Target journal for the single rod + dimer article: **Plasmonics** (Springer, sn-jnl template), chosen with the supervisor; fallback Journal of Optics (IOP); PRA/Optics Express considered for the trimer article. Build: `python isi/analysis/article.py && python isi/paper3/make_article.py && python isi/paper3/plasmonics/make_plasmonics.py`.
- (2026-12-04) Never add personal or institutional details the user did not give (street addresses, postcodes, extra affiliations, e-mails, phone numbers): affiliation is only "Department of Physics, Faculty of Science, University of Isfahan, Isfahan, Iran". Write manuscripts at top-journal level: formal, precise, human prose, literature context with verified references, a summary table, a limitations section; no casual phrasing; never overstate a number (check every claim in the abstract against the data).

## 4. Defense slides

- Every slide has a number. No Q&A slide.
- (2026-11-08) Use our own results for figures equivalent to those in the papers the supervisor suggested (e.g. LDOS of the rod), with numbers consistent with the text. For the nanosphere, if we have no suitable figure, use the suggested papers' figures with references on the last slide.
- Numbers and labels must not overlap; captions under plots must be large enough to read.

## 5. Running simulations (lab PC, laptop, GitHub)

- (2026-11-23) **Do not poll long runs often (it wastes the user's tokens).** Estimate the total remaining time, check once at about half of it (fix failures then), then once more at the expected end. No 2-hour waiter loops or frequent status messages.

- (2026-11-04) **Give one comprehensive script that runs everything needed** (all checks, all cases) for days if necessary. Never hand out a series of short runs that each need a new start.
- The lab kit must: download everything at the start and then work fully offline; detect MATLAB, Lumerical and COMSOL and their licences, and use what exists; run smoke tests first; predict the remaining time from measured steps without loading the CPU; resume after a restart; package the results as a zip. The kit lives in `labkit/` and the update zips in the repo root.
- Supervisor's PC: Windows 10, Xeon 6 cores / 12 threads, 64 GB RAM, MATLAB R2018b + MNPBEM, Lumerical v241 (FDTD), no COMSOL. The user may run it for up to a week. Users' laptop: HP ProBook 645 G4, Ryzen 5 Pro 2500U, 32 GB.
- (2026-11-20) Prefer **GitHub Actions** for heavy runs where possible: matrix jobs, a `trigger.txt` push to start them, results committed by the workflow. Use `gh api` REST only.
- Git: work on the session's branch, no pull requests, commit footer as instructed, never put model identifiers in commits.

- (2026-12-03) Lesson: parallel MATLAB workers on the supervisor's PC stalled for ~2 days (30 % CPU, no progress), most likely because several big BEM solves started at once and Windows swapped. Rule: never start a solve that does not fit in free RAM; big solves one at a time; show what each worker is doing and since when.
- (2026-12-05) PC stall of late Nov: the supervisor's HDD showed no activity, so "swapping" was NOT the proven cause. The last unfinished job was L318 single, mesh 2.5 nm, lambda 1250 (13350 faces, ~30 GB, ~1 h per solve); it is not needed. Never state a cause of a failure without evidence from logs; say what is known and what is not. Paper-1 checks are done: on the PC use option 3 (trimer only), not option 1.
- (2026-12-08) PC trimer run (option 3, started 12-05) deadlocked on 12-06 03:59: all 4 workers 'waiting for another worker' on L288_R25_c0_179_a90_L3_288 h=5 lambda 1550 whose lock was held by a live MATLAB that was not solving it (8 MATLAB processes running; probably a leftover/hung process). Fixes: locks older than 12 h are stale and their owner is killed; tr_wait logs the lock owner every 30 min; jobs that cannot fit in RAM are skipped (h=3 trimer mesh check needs >100 GB); memory estimate x1.25 (tr_faces is ~20% low). Before restarting a run, always end all MATLAB processes in Task Manager.
- (2026-12-13) Trimer campaign (PC, option 3) finished 12-12: data in isi/results/pc_trimer, analysis isi/analysis/trimer.py (fig_t1..t3, trimer.json). Workers 2, 4, 1 stopped silently (12-08, 12-09, 12-10; no error file, cause unknown); worker 3 finished everything thanks to the 12-h lock takeover, but worker 1's summary/zip were never written -> always be able to rebuild the summary from raw csv. Result: at the gap centre no trimer beats the tuned dimer (third rod on the circle: Fp x0.76-0.92; far away: ~1.0); parallel rod (dolmen) +20% at 1320 only; the third rod mainly adds a y-polarised channel and raises Fp 10 nm off-centre towards its tip (up to 2.2x at 1550). The user's .rar transfer was partly damaged (155 files incl. ~11 result csv).
- (2026-12-13) Next-paper direction (proposed to the user, awaiting supervisor's OK): ring-trimer as a telecom antenna that preserves polarization entanglement of XX-X cascade pairs (balanced Purcell x/y ~ 180-195, polarization Lamb-shift difference < 1 ueV at y=5 nm, R=20, phi=90, 1550 nm) -> concurrence 0.97 even with 20 ueV FSS (dimer ~0.01; dielectric Fp=15 ~0.31). Continues the supervisor's own work (Moradi, Bagheri Harouni, Naderi, arXiv:1709.04131). Prior art to cite: Maksymov et al. PRA 86, 011801 (2012) cross antenna. First estimate: isi/analysis/entangle_quick.py. Never promise a journal level.
- (2026-12-28) Supervisor on the trimer report: the topic is about how entangled photons are generated -> worth considering (approved direction); also study the perpendicular dipole; he will run any further simulation on his own PC if we send the program and how to run it -> send lab_trimer_ring.zip (RUN_ENTANGLE.bat; all 25 positions with x, y, z and 45-deg dipoles in one solve, so the perpendicular dipole is included).
- (2026-12-28) Entanglement follow-up kit verified end to end: CI 'entci' runs all 26 positions (cross through (0,5,0)) incl. tilted rod, and isi/analysis/entangle_full.py processes the output (principal Purcell, Lamb difference, z dipole, concurrence, tolerance lines). Coarse CI already shows C(20 ueV) > 0.9 over y ~3-6 nm, x within +-2 nm, z flat. Final lab_trimer_ring.zip rebuilt (954 files, CRLF .bat).

## 6. How to think about modelling (supervisor's approach, chat of 2026-11-22)

- **Model first, compute later.** Finalize the model together with the user and supervisor (Hamiltonian, assumptions, inputs, solution levels) before any computation. Then compute only when told.
- **Before solving, say explicitly:** which model will be solved, where every input comes from (file and column), and how it enters the equations. The supervisor checks this.
- **Every approximation needs a reason.** A fit, an ansatz or a simplification (e.g. Lorentzian modes) must be justified. Prefer keeping quantities tied directly to their physical origin (the Green function) over phenomenological fits. Be ready to explain *why* a fit was used and what it costs.
- **Start from the fundamental theory.** For emitters near metal nanostructures, think in macroscopic QED (Welsch). The near field of a finite metal nanostructure becomes discrete, so the environment need not be treated as a continuum. Truncate the Hilbert space to solve.
- **Show where each physical effect enters.** For example: Purcell rate and coupling constant (both from G), Lamb shift (Re G), laser field plus scattered field. Check that nothing is counted twice and nothing is missing.
- **Do not assume a regime.** Plasmonic coupling is often strong and may need non-Markovian dynamics. Decide weak or strong, and Markov or not, from numbers computed for each geometry, never by habit. When claiming a regime, give the numbers.
- **The goal is traceability:** the effect of every geometric parameter must be followed through the intermediate physical quantities to the final observables (g2(0), I, brightness).
- When there are alternative methods, present the advantages and disadvantages of each honestly, give a recommendation, and let the supervisor decide.
- (2026-11-22) **Before proposing new runs, list what already exists and reuse it.** Say clearly what is new and why it is needed. Choose the cheapest set of runs, e.g. several emitter positions in one BEM run, or a coarser mesh where it is proven sufficient.
- **Use one model for all structures** (single rod, dimer, trimer) so the results are directly comparable.

## 7. Physics and modelling decisions

### Antenna (gold nanorods at 1550 nm, host n = 1.5)
- Final trimer design: `L275_R295_A0_Y160_H3` (dimer arms 275 nm, gap 40 nm, D = 60 nm, R3 295 nm parallel at y = 160 nm). BEM (MNPBEM, retarded), Johnson–Christy gold. Data: `isi/results/bem_extra/tri2_*`. FDTD (Lumerical) is the cross-check.
- Mesh convergence must cover a **wider range of mesh sizes** (supervisor).
- Johnson–Christy gold data has known issues: always check the sensitivity to other gold datasets.
- Geometry studies requested: bring R3 closer (down to ~20-30 nm), then rotate it. Plot g2(0) and indistinguishability against the geometric parameters (R3 distance, angle, gap, ...). Include directional emission and propose a waveguide path for the emitted light.

### Quantum emitter model (decided 2026-11-17 to 2026-11-22)
- Goal: photon statistics (g2(0), indistinguishability, brightness) of a quantum-dot emitter near the designed nanorods, and how the geometric parameters change them.
- The field acting on the emitter = **laser drive + field scattered by the nanorods** (open cavity). Both must be in the model.
- **Purcell effect and the emitter-field coupling both depend on the Green function** and must both enter the quantum mechanics.
- **Final model = macroscopic QED (Dung-Knöll-Welsch quantization) built directly from the Green function.** No quasinormal modes, no Lorentzian fit; the earlier two-mode model is kept only for interpretation. Spec: `isi/report/model_green_final.src.html`.
  - J(ω) = (ω²/πħε₀c²) d·Im G(r₀,r₀;ω)·d gives both the coupling and Purcell. Γ is not a separate input: it emerges from the coupling. Never add Γ D[σ⁻] on top of the explicit field (double counting).
  - Three Green functions: G(r₀,r₀) for rate, Lamb shift and memory kernel. G(r_det,r₀) for detection, radiative fraction and NA collection. G(r₀,r_L) (reciprocity) for the local laser field K(ω).
  - **Do not assume weak coupling or Markovian dynamics.** Compute the regime criteria from G for every geometry (memory time, Γ_peak against the J width, drive against memory).
  - Solution levels: (1) Markov, (2) TCL2 memory kernel, (3) near field discretized in frequency (g_k = √(J(ω_k)Δω)) with the Hilbert space truncated at 2 excitations. Level 3 uses a **non-uniform frequency grid** (fine near ω_e, coarse far away; plan A), with convergence tests.
  - Outside the BEM window (1100-1900 nm), use δ_out from Re G. No extrapolation.
- (2026-11-22) Emitter intrinsic lifetime **τ₀ = 1.5 ns** (in the host), λ_e = 1550 nm, dipole x at the gap centre (other positions for sensitivity). Defaults until changed: pulse 200 fs Gaussian π (local field), laser on the shifted line, γ* = 1 and 10 µeV, NA 0.9 (1.3 for comparison).
- (2026-11-22) **Supervisor's next study (basis for the paper if the results are good):** with one model, (a) a single nanorod with the emitter facing its tip, with the emitter-tip distance varied; (b) two collinear nanorods tip to tip, with the emitter at the centre and the gap varied; (c) the three-rod antenna. Draw each geometry correctly (to scale). New BEM runs go on GitHub (`bem-extra` workflow, `job_tri2`: `S` = single rod, `G` = gap, `P` = emitter line).
- Emitter material and size: a telecom quantum dot (choose material and size, then report g2(0), indistinguishability and dynamics). The supervisor will send a file with A and Γ to use.

### Tamm-plasmon study (with Prof. Paternò)
- Meep 3D FDTD is the validated tool. Draw conclusions from **full-device runs only**, not the zeroth-order cascade. Use realisation-mean spectra and paired seeds. P = 0.8 µm cells (P = 0.3 µm gives grating artefacts).
- State the grid sensitivity of island films honestly. The round-8 convergence check: dip shift +61 nm vs +66 nm (5 nm vs 3.3 nm grid).
- (2026-11-23) The supervisor approved the English Tamm report (`tamm/report/tamm_report_en.pdf`); it is being sent to Prof. Paternò as a reply in his thread (his reply of 2026-11-05 said "go ahead").
- Lumerical is not needed for the Tamm work. The Lumerical priority is nanorod campaign 3 on the supervisor's PC (`lab_update_c3.zip` → `C3.bat`).

- (2026-11-29) Supervisor meeting: (1) always show the chain Green function -> Fp -> Gamma_T -> final observables explicitly, with a worked numeric example; (2) report the antibunching time tau_ab (as in the 2017 paper) as a main quantity, g2(tau) alongside, and solve the paper's Hamiltonian in its regime (CW, weak Rabi, adiabatic) plus the exact master equation; (3) compute for 1, 2 and 3 rods, dipoles along and perpendicular to the rod, emitter angle around a rod, rod length and distance; (4) always check dependence on non-physical parameters (approximations, pump strength, pulse width, detector jitter, mesh, wavelength grid, tau0); (5) first paper = single rod + dimer, trimer later covering all geometries (R3 angle, distance, length, position).
- (2026-11-29) Trimer direction: circle of radius R centred on the emitter through both dimer tips; R3 with one tip on the circle, rotated by phi (90 deg expected best); then R3 slid left/right; targets 1320 AND 1550 nm; goal: everything enhanced for indistinguishable single photons. Campaign code: `labkit/trimer_ring/` (zip `lab_trimer_ring.zip`, runs on the supervisor's PC, no duplicate solves).
- (2026-11-29) **Never critique the supervisor's papers** in reports or chat. Use them as the framework, show agreement, and present our extensions (full solution, pulsed, real metal) neutrally as our own results. Focus on our own article.
- (2026-11-29) The supervisor's own paper (Bagheri Harouni & Rafieian Najaf Abadi, Plasmonics 12:1-8 (2017), QD near one/two metal spheres, DKW Green function, CW weak drive, anti-bunching time vs distance) is the group's prior work: treat the single rod / dimer / trimer distance study as its nanorod, telecom, real-gold generalisation; cite it and compare with it explicitly.- (2026-12-18) Paternò + Andrea Rossini (who ran the experiments) answered with PDF comments. Main points: (1) our Validation table rendered empty (long last cell pushed the column off the page) -> always check every page of a PDF before sending; (2) test silver amorphization (their Chem. Phys. Rev. 2, 021401 (2021), doi:10.1063/5.0042547: agglomeration, amorphization, absorption bleaching/blue shift, dissolution) and uniform thinning of the islands, not only an AgCl interlayer; (3) their planar WVASE/TMM models (SI of Adv. Opt. Mater. 2025, e03019) reproduce the trend qualitatively -> soften 'planar cannot reproduce'; their TMM filling factor 57 %; (4) simulate 8 deg incidence; (5) interlayer raises R on the blue side and does not attenuate the dip; 55-110 nm interlayer judged implausible ('boh'). Facts: 'after' spectra dried without washing (dried PBS residue!), exposure ~15-16 h overnight at ~20 C, no adhesion layer, time series gave only broadening. Reports to them still go through the supervisor first.
- (2026-12-18) Their own TMM (SI of arXiv:2601.03795 / nap2.70138): SiO2 110 nm, TiO2 90 nm, filling factor 0.57 for both (43 % pores, Maxwell-Garnett), Ag 33 nm with filling factor 0.82; they say their simulated Tamm dip is narrower than measured. With SEM thicknesses fixed our Bruggeman fit gives 44 % / 38 % porosity, rms 3.1 % (vs 2.8 % for our thinner, denser fit): the DBR optics cannot decide, so use the SEM/high-porosity DBR. With it, filling the pores of the top layers under the silver (AgCl from converted Ag) red-shifts the Tamm dip +44..+54 nm in a flat-Ag planar check, without any extra layer; the bare-DBR control (<=1 nm) excludes water left in the pores (+58 nm if all filled). Round 9 (H_/HG_ cases, 36 runs) tests this in 3D with amorphisation, thinning, dried-PBS residue and combinations.
- (2026-12-19) Round 9 results (H_ runs, SEM porous DBR, 2 seeds; 2 runs cancelled): pore filling of the top TiO2 (+SiO2) with AgCl gives a continuous shift +40..+51 nm (paired up to +64) and a rise at the old dip of +42..+46 % (measured +39 %) -> best match so far, but only ~half the shift and the dip gets deeper (dR -16 %, measured +2/+15 %). Amorphisation, thinning to 60 % jump to the ~790 nm minimum; thinning 80 % and residue: no shift. Ag on glass: amorphisation (wp x0.9, +0.3 eV) -11.4 % ~ VLP -12.1 %; thinning 80 % -5.1 % ~ PBS -5.5 %; residue +5 % (wrong sign). The blue-side R increase Rossini questioned is also in their own data (+15 / +22 % measured vs +15..+22 % simulated). Mixing spectra (laterally inhomogeneous conversion) moves dR toward 0 without losing the shift. Script tamm/analysis/round9.py, figures tamm/figures/fig_r9_*.
- (2026-12-19) User chose more simulations before the revised report. Round 10 (K_ cases: pore filling + thin AgCl interlayer / thinning / amorphisation; seed 3 of the main H_ cases). Planar check of 8 deg unpolarised incidence: absolute dip -2.5 nm, pore-filling shift unchanged (+44.5 / +54 nm) -> answer to Rossini's question.
- (2026-12-19) Round 10 results (paired means over realisations): pore filling of top TiO2 with AgCl +49 nm (3 seeds), top TiO2+SiO2 +61 nm; + 20 nm AgCl interlayer (or TiO2+SiO2 + 10 nm) +71 nm, dR -6 %; + interlayer + amorphised Ag +76 nm, dR -15 %; + thinning/amorphisation alone add little shift. Best ~85 % of the measured +85 nm, rise at old dip +51..+56 % (measured +39 %). Dip always gets deeper in the model (measured shallower) -> open issue; lateral inhomogeneity (spectra mixing) is the only mechanism found that makes it shallower. Mass balance: 54 nm AgCl ~ 22 nm of the 33 nm Ag, while the model keeps the full island film -> state honestly.
- (2026-12-21) Round 11 started (Q_ cases: mass-consistent AgCl conversion, film-side predictions, grid check of the best case, amorphisation points). Authors' MATLAB TMM ported (tamm/analysis/authors_tmm.py): their DBR curve reproduced to 5e-6; their published TD curve (dip 625 nm, R 54 %) is NOT reproduced by the parameters printed in their code (dip 641, R 35 %) -> ask politely. FIG S6 xlsx: the TMM columns are on their energy grid (E = 1 + 0.005 i eV, 701 rows), not on the wavelength column; our old figS6_tmm.csv was misaligned (fixed; it was only used in an internal figure, never sent). Their code puts TiO2 first on the glass (SiO2 under the silver), the paper says SiO2/TiO2 bilayers and our fit prefers SiO2 first -> ask. In their planar model the predicted shift of the same change flips sign with the layer order (amorphisation +50 nm vs -55 nm): the planar dip is not robust enough to discriminate mechanisms; say this diplomatically.
- (2026-12-21) Round 11 done; Tamm dip now tracked as the FIRST minimum after the stop band (mechanisms3d.tamm_dip): silver-only changes move it <= 15 nm (the v1 'jumps' were a deeper broad minimum at ~790 nm). Mass-consistent conversion keeps +33..+68 nm; grid check of the best case +72 vs +72 nm; inhomogeneous fit PBS f 0.69 (dR -0.2 vs +2.1, rise +38 vs +36), VLP leaves ~12 % attenuation unexplained (supports their VLP claim). Film-side predictions: R edge 629 -> ~667 nm, T(720-850) 18 -> 28 % if Ag consumed. Revised report: tamm/report/tamm_report_v2_en.pdf (13 pages, response table in Section 1) -> supervisor approval before sending.
- (2026-12-21) Self-review of report v2 (user asked for an outside-view check): measured spectra must use the deepest minimum (as in v1: PBS +87 / dR +2.3 / rise +39; VLP +83 / +14.7 / +39); the first-minimum tracker is for simulated spectra only (noisy flat bottoms). Always re-check that every number in a revised report matches the previous version or explain the change; state which converted state a fit uses (mass balance); add consistency checks the reader will ask for (bare-DBR control vs salt/water in the top layer: +5..+7.5 nm, excluded; transmission vs Fig. 1).
- (2026-12-28) Supervisor approved tamm_report_v2_en.pdf for Paternò/Rossini: 'answers to the comments and results are good; the key is agreement with experiment, which only their team can provide -> send it and see what they say' (they are on end-of-year holidays, reply may take ~2 weeks). Send only the PDF, reply-all in the existing thread (Rossini in copy).

### Trifolium study (with Dr. Amos Kiyumbi, 2026-11-29)
- His paper: arXiv:2603.09279 (single author; now in Optics Communications): FIB-milled trifolium V-groove nanocavities in Au(111) microplates, 15x15 square arrays, pitch ~1.35 um, depths 300/350 nm, reflection 450-900 nm, NA 0.4, normalised to a silver mirror; long-wavelength minimum 716 -> 779 nm. No simulations in the paper. He asked us to reproduce one measured plot first, then a follow-up paper on the cavity modes. Tool: Meep 3D on GitHub Actions (as for Tamm).

## Change log
- 2026-11-22 Skill created from the full conversation history.
- 2026-11-22 Supervisor's single rod / dimer / trimer distance study recorded (section 7).
- 2026-11-22 Added section 6: the supervisor's way of thinking about modelling (from the chat of 2026-11-22); physics decisions moved to section 7.
- 2026-12-04 Rule: no unrequested addresses/details; first-rate professional manuscript style.
- 2026-12-05 PC stall cause unproven (no disk activity); use option 3 for the trimer.
- 2026-12-08 Trimer deadlock on the PC diagnosed and fixed (lock timeout, skip too-big jobs).
- 2026-12-13 Trimer campaign results analysed (no centre gain; off-centre/polarisation gain).
- 2026-12-13 Entanglement-preserving trimer idea recorded.
- 2026-12-18 Paternò/Rossini comments on the Tamm report recorded.
