# Changelog

## 0.3.0 - 2026-12-18

- Added [`references/figures-and-tables.md`](skills/academic-writing/references/figures-and-tables.md) synthesizing figure, table, plot, diagram, caption, and layout craft rules adapted from Princeton Z-Lab's *Figure & Table Guide* (Self-Contained Skim Test, `\captionsetup{font=footnotesize}`, vector `.pdf` & headless Chrome `--print-to-pdf` + `pdfcrop` workflow, pure-black academic diagram contrast vs. gray web cards, Arial/Helvetica labels at 100%-zoom caption size, round Y-axis ticks, zero vertical table rules, meaningful decimal precision, full-width primary figures, and symmetric subfigures).
- Expanded [`SKILL.md`](skills/academic-writing/SKILL.md), [`editorial-principles.md`](skills/academic-writing/references/editorial-principles.md), [`structural-triage.md`](skills/academic-writing/references/structural-triage.md), and [`venue-and-register.md`](skills/academic-writing/references/venue-and-register.md) with Z-Lab *Paper Writing Guide* principles: 2–3 sentence explicit contribution clarity, keeping implementation weeds out of the Introduction, 5–8 line single-point paragraphs, `\citet` vs. `\citep` citation-removal grammar, mandatory citation spacing, zero contractions, citation-backed `"commonly assumed"` claims, Conclusion going beyond the Abstract, Appendix equal rigor (plus TOC when >5 pages), honest failure-case analysis, and pre-arXiv `.tex` comment cleanup.
- Added 8 automated `aw_lint` rules (`AW208` contractions, `AW209` unbacked `"commonly assumed"`, `AW210` missing space before citation or `\citep` used as grammatical subject, `AW601` vertical lines in `tabular`, `AW602` raster `.png`/`.jpg` in `\includegraphics`, `AW603` telegraphic `<6`-word figure/table captions, `AW604` unlabeled or unreferenced floats, and `AW605` float-only sections/subsections) with full `pytest` coverage (32 tests).

## 0.2.0 - 2026-12-17

- Added unified same-length character-masking lexer (`aw_lint`) for LaTeX (`.tex`) and Markdown (`.md`, `.Rmd`, `.qmd`) with `--follow-inputs` multi-file expansion, `% aw:protect-begin/end` protected spans, and hidden prompt-injection checks (`AW901`).
- Upgraded `--compare` evidence-preservation engine to compare citation, label, cross-reference, normalized mathematical expression, numeric literal, macro, and theorem-environment multisets alongside verbatim protected ranges.
- Added canonical venue and task-register profiles (`stats-journal`, `math-journal`, `ml-conference`, `supplement`, `proposal`, `snippet`) in `assets/profiles.json`.
- Added explicit decision priority, epistemic lock, referential-consistency rules, and statistical design controls for supplementary experiment proposals.
- Added anonymized descriptive reference statistics across 13 full-text LaTeX manuscripts (`benchmarks/`) and custom `.tex` calibration script, plus `pytest` unit and packaging test suite (`tests/`).
