---
name: scaps-thesis
description: Workflow, rules and accumulated lessons for perovskite solar-cell theses simulated with SCAPS-1D and written in Persian (University of Kashan template) - parameter sourcing, SCAPS .def/script generation, running on the user's Windows PC, result checking, figure/table/Word generation, physical analysis, topic selection and how to talk to this user. Use for any task in this repo about SCAPS simulation, thesis chapters, result analysis, defense packages, new thesis topics, or messages to Amin. Self-updating - append every new lesson to LESSONS.md.
---

# SCAPS-1D perovskite thesis skill

Read this file fully, then the reference that fits the task:

| Task | Read |
|---|---|
| Building parameter tables, choosing sources | `references/parameters.md` |
| Writing .def files / scripts, running SCAPS, parsing outputs | `references/scaps.md` |
| Interpreting results, physics arguments, chapter analysis | `references/physics.md` |
| Word/PDF chapter, figures, Persian typography | `references/writing.md` |
| Choosing or improving a thesis topic | `references/topics.md` |
| Anything | `LESSONS.md` (newest lessons win over older text) |

## Non-negotiable rules

1. **Sourced parameters first.** Before any simulation, build a table where every number has
   reference + table number + page. Read the table image/PDF yourself; never trust a thesis table
   or a friend's numbers. Watch for unit typos in papers (m-3 vs cm-3, "cm3" for cm-2).
   A missing material column (e.g. WOx) must never be filled with another material's values.
2. **Validate first.** Reproduce one published cell (Voc, FF at least) before the study runs.
   State openly which parameters were assumed.
3. **One run for the user.** Everything goes in ONE script + one INSTALL bat + one COLLECT bat.
   Never ask the user to do many separate runs. Include follow-up sweeps in the same script
   when they can be foreseen (thickness optimum location is NOT known in advance - sweep wide).
4. **Results come only from SCAPS.** Do not cite or present the internal Python drift-diffusion
   solver (`sim/dd1d.py`) as a result source; it is only a parameter container / sanity check.
5. **Check every output** (failed-run detection, Voc artefacts, stopped-before-Voc) before
   plotting. Drop bad points; say so in the text as convergence limits, never invent values.
6. **Final deliverables never mention superseded/flawed earlier simulations.**
7. **Academic integrity.** Help write, analyse and edit for clarity. Do not "humanize" text to
   hide AI use or help evade AI detectors; recommend the user discloses AI assistance per
   university rules. Do not write about the user's experimental work unless asked.
8. **Safety.** Do not run executables from downloads. Do not send email from anyone's Gmail
   without explicit approval. Commit/push only to the session's designated branch.

## Working with this user

- Reply in Persian, short, concrete. Give exact Windows CMD/double-click steps, one runnable file.
- Weak internet: keep zips small (<10 MB if they pass through Google Drive connector, which caps
  downloads at 10 MB); split raw outputs into a separate optional zip.
- Telegram texts: plain separate lines, no periods, no commas, no ZWNJ (write "میشه" not
  "می‌شود"), casual tone like the user's own; put the whole text in ONE code block for copying.
- Read the user's message literally (count the topics they sent, keep their numbering). Do not
  re-introduce things they did not mention.
- SCAPS on the user's PC: `C:\Program Files (x86)\Scaps3306`, project folder
  `D:\work\payaname\run\...`; SCAPS must be opened with "Run as administrator".
- Laptop sleep stops SCAPS; tell the user to set "never sleep / lid close = do nothing" for long runs.

## Self-update protocol (do this at the end of every task)

1. If you learned something new (a SCAPS quirk, a user preference, a physics argument that
   worked, a mistake to avoid, a good source), append it to `LESSONS.md` under today's date:
   `- [area] lesson - why/evidence`. Areas: scaps, params, physics, writing, topics, user, tooling.
2. If a lesson contradicts text in SKILL.md or a reference, fix that text too and note it.
3. Keep entries short; merge duplicates; never store secrets, emails or personal data.
4. Commit with the other work on the designated branch.
