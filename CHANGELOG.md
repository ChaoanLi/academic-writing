# Changelog

## 0.2.0 - 2026-12-17

- Added unified same-length character-masking lexer (`aw_lint`) for LaTeX (`.tex`) and Markdown (`.md`, `.Rmd`, `.qmd`) with `--follow-inputs` multi-file expansion, `% aw:protect-begin/end` protected spans, and hidden prompt-injection checks (`AW901`).
- Upgraded `--compare` evidence-preservation engine to compare citation, label, cross-reference, normalized mathematical expression, numeric literal, macro, and theorem-environment multisets alongside verbatim protected ranges.
- Added canonical venue and task-register profiles (`stats-journal`, `math-journal`, `ml-conference`, `supplement`, `proposal`, `snippet`) in `assets/profiles.json`.
- Added explicit decision priority, epistemic lock, referential-consistency rules, and statistical design controls for supplementary experiment proposals.
- Added anonymized descriptive reference statistics across 13 full-text LaTeX manuscripts (`benchmarks/`) and custom `.tex` calibration script, plus `pytest` unit and packaging test suite (`tests/`).
