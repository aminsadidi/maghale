# Persian thesis writing (University of Kashan template)

## Format
- Template `thesis_MAGeI3/word/rahnama_template.docx`; body B Nazanin 12, line spacing 1.2
  (w:line 288), headings B Titr; Latin text Times New Roman.
- Generator pattern: `thesis_MAGeI3/word/make_chapter4_v2.py` + `docx_helpers.py`
  (RTL runs, mixed Persian/Latin, Persian digits via `fa()`, decimal separator U+066B).
- All numbers Persian digits with Persian decimal separator; panel labels (الف) (ب) (ج) (د).
- Equations: Persian digits except subscript labels; numbered (4-1)...
- Two-pass build (dry run for numbering, then real) so cross references are correct.
- Non-breaking hyphen in terms like J-V, C-V. Scan output for: English digits, "nan", raw markup, leaked dict text.
- PDF preview: LibreOffice, export only the chapter page range; swap B Titr -> B Nazanin in a temp copy.

## Chapter 4 structure that worked
4-1 introduction; 4-2 method (software, structure, parameters tables, defects, interfaces, contacts,
optics, validation with a published cell); band diagram and offsets; optimisation steps (one section
each, each with figure + table + mechanism); mechanism section (recombination, interface gap);
C-V; temperature; defect density; offset sensitivity; doping; comparison with previous studies;
limitations (numbered); conclusion (numbered + key-results table); future work (numbered).
Minimum ~30 pages; 15-20 figures; every figure discussed in text.

## Style
- Clear academic Persian; each claim backed by a number from the tables.
- Never mention older/flawed simulations or the Python solver in deliverables.
- Give the user reminders for other chapters (Ch.3 tables, new references, abstract) after delivery.

## Figures
- matplotlib, dpi 300, consistent colours, axis labels with units; data also exported as CSV and
  an xlsx with one sheet per figure (for Origin).

## Package
- 1_Thesis (docx + chapter PDF), 2_SCAPS (def, scripts, bats, generators), 3_Figures, 4_Data
  (csv, xlsx), README_FA.txt with run steps; raw SCAPS outputs as a separate optional zip.
