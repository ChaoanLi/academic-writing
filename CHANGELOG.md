# Changelog

## 1.5.1 - 2026-12-19

- **Canonical Textbook Test Fixtures & Clean Double-Blind Hygiene**:
  - Standardized all unit-test synthetic fixtures onto classic public statistical and optimization benchmarks (James-Stein shrinkage, ridge regression, SVRG stochastic variance reduction, and conformal prediction) for universal domain neutrality.

## 1.5.0 - 2026-12-19

- **Prior-Literature Attribution & Related-Work Exclusion in Empirical Design Audits (`skills/paper-rigor/scripts/number_trace.py`)**:
  - Updated `audit_empirical_design(tex_text, design="auto")` to strip `\section{Related Work}` / `Literature Review` / `Prior Work` and third-party attributed citation sentences (`_extract_own_study_prose`) before inferring the manuscript's own study design or evaluating `_has_causal_design_cue` / `_has_unnegated_causal_overclaim` — preventing observational studies that discuss prior RCTs in *Related Work* from being misclassified as `rct` or having genuine causal overclaims suppressed.
  - Propagated `--follow-inputs` unresolved input tracking into `empirical_design_audit` JSON output.
- **Root-Relative & Security-Preserving Legacy Directory Filtering (`skills/code-release/scripts/release_audit.py`)**:
  - Switched directory exclusion checks to root-relative path components (`fp.relative_to(root).parts[:-1]`) so ancestor directory names outside the repository never mask files.
  - Unreferenced top-level legacy directories (`archive`, `legacy`, `deprecated`, `history`, `reviews`, `candidates`) now skip non-security path/scratch checks by default under development/reproducibility profiles (reported explicitly via `skipped_legacy_dirs` and `skipped_legacy_non_security_issues`, overridable with `--include-legacy` and disabled in `double-blind`), while **always** enforcing `CR106` secret/API-key and `.env` leak scanning.

## 1.4.0 - 2026-12-19

- **Per-Library RNG, 6-Hyperparameter Reconciliation & AI-Toy Codebase Audit (`skills/code-release/scripts/release_audit.py`)**:
  - Upgraded `CR104` to track RNG usage and seeding independently per library (`random`, `numpy`, `torch`, `R`), closing the loophole where `torch.manual_seed` masked unseeded `np.random` calls.
  - Added `CR108` (6-hyperparameter paper-vs-code reconciliation across `learning_rate`, `batch_size`, `weight_decay`, `epochs`, `num_seeds`, `significance_alpha`), `CR109` (silent `except: pass` & synthetic dummy-data fallback inside exception handlers), `CR110` (leftover scratch `*_v2_final*` scripts), `CR111` (excessive AI restatement comments), and `CR205` (README emoji spam & dead placeholder badges).
- **Empirical Causal-Identification Design Checks & Craft Rules `AW815`–`AW817` (`number_trace.py`, `craft_layers.py`)**:
  - Added `--design {auto,theoretical,rct,did,iv,rdd,observational}` to `paper-rigor` (`number_trace.py`) verifying parallel-trends/clustering (`did`), first-stage strength/exclusion (`iv`), bandwidth/McCrary density (`rdd`), balance/attrition (`rct`), and observational causal-verb restraint.
  - Added `AW815` (Related Work author-by-author laundry-list detector), `AW816` (unanchored filler `"We conduct extensive experiments"` contribution bullet), and `AW817` (causal overclaim on observational data without an identification design).
- **`aw.review/2` CLI Compatibility & CI-Verified `CAPABILITIES.md` + `AGENTS.md`**:
  - Enabled `build_review_html.py` CLI entrypoint to accept both `aw.review/1` and `aw.review/2` directly, and added CI-verified [`CAPABILITIES.md`](CAPABILITIES.md) and [`AGENTS.md`](AGENTS.md).

## 1.3.0 - 2026-12-19

- **Two-Phase Overhaul vs. Polish Modes, Reverse-Outline & Structural Crosswalk (`aw_lint/overhaul.py`, [`docs/LIFECYCLE_OVERHAUL_PLAYBOOK.md`](docs/LIFECYCLE_OVERHAUL_PLAYBOOK.md))**:
  - Added `--overhaul-diagnose` to `audit_manuscript.py` for pre-submission tear-downs and post-rejection relaunches—diagnosing `PACKAGING_WEAK_TITLE`, `PACKAGING_SLOP_LEXICON`, `PACKAGING_NO_QUANT_ANCHOR`, `BURIED_PUNCHLINE` (Gopen & Swan 1990), `BLOATED_PRELIMINARIES` (Belcher/Cayley Reverse Outlines), `ORPHAN_SECTION`, `DUPLICATE_EXPOSITION`, `APPENDIX_BURIAL`, and `EXPERIMENT_REDO_NEEDED` rather than defaulting to timid prose-narrowing.
  - Added `--crosswalk <before.tex> <after.tex>` computing deterministic `Old -> New` section/theorem/figure mappings (`Theorem 1 in §3 (formerly Theorem 2 in §4)`) and verifying zero dangling `\ref`/`\Cref` targets.
- **`aw.review/2` Workbench Multi-Option Packaging & Dry-Run Response-Letter Guard (`schemas/aw.review.v2.json`, `build_review_html.py`, `apply_decisions.py`)**:
  - Added `packaging_alternatives`, `structural_overhaul`, and `experiment_redo` proposal cards with interactive `selected_alternative` option picking, `--crosswalk` locator injection in `response_letter.tex`, and `[DRAFT PREVIEW]` banner stamping when `response_letter.tex` is compiled under `--dry-run`.
- **Subtraction-Safe `L1` Ratchet Epochs (`aw_lint/ratchet.py`)**:
  - Made `L1` citation and numeric-literal locks distinct-set subtraction-tolerant (cutting duplicate repetitions passes while dropping any cited key or distinct number blocks `L1`), and added `--ratchet-rebaseline` / `--ratchet-restore --archive-id <id>` epoch transitions exempt from false oscillation blocks.

## 1.2.0 - 2026-12-19

- **Six-Layer (`L0`–`L5`) Monotonic Ratchet, Two-Sided Envelopes & Generated Constraint Book (`aw_lint/ratchet.py`, `constraints/layered_constraints.json`, [`docs/LAYERED_WRITING_CONSTRAINTS.md`](docs/LAYERED_WRITING_CONSTRAINTS.md))**:
  - Added hash-chained `--ratchet-init` / `--ratchet-verify --layer L0..L5` non-regression verifier modeled after LLVM `PreservedAnalyses` pass invalidation and `betterer` componentwise defect ratchets, preventing multi-pass edits from breaking lower-layer theorem quantifiers, citations, numbers, or two-sided peer scaffolding envelopes, with `A -> B -> A` oscillation detection and PI-signed `reopen` tickets.
  - Added `tools/generate_constraint_docs.py` (`--check` enforced in CI) compiling `docs/LAYERED_WRITING_CONSTRAINTS.md` deterministically from `constraints/layered_constraints.json`.
- **Deep Paper-Craft & False-Pass Closure (`aw_lint/craft_layers.py`, `AW801`–`AW814`)**:
  - Closed per-theorem quantifier-swap loophole in `aw_lint/evidence.py` (`theorem_scoped_bindings`: swapping `"for all"` and `"for some"` between two theorems now triggers an immediate `--compare` integrity diff).
  - Added `AW801`–`AW803` (`L2` Spine: unanchored Contribution bullets, `we prove` without theorem/proof environments, and defensive disclaimer diffusion across $\ge 3$ sections), `AW804` (`L1` Main-vs-Appendix theorem restatement drift recommending `thmtools` `restatable`), `AW805`–`AW807` (`L3` unused `\label` assumptions, opening zombie notation, and `"under the above conditions"` theorem opacity), `AW808`–`AW810` (`L4` antagonistic citation verbs near `\cite` exempting `Naive Bayes`, Doumont label-only `"Overview of our framework."` captions, and `\pm` without SD/SE/CI disclosure), and `AW812`–`AW814` (`L5` negative `\vspace`/`\baselinestretch`/`geometry` desk-reject hacks, unresolved `??` & URL shorteners, and non-anonymous double-blind repo URLs).
  - Hardened `tex_fingerprint.py` with flattened SHA-256 peer deduplication, honest $K<4$ `descriptive_uncalibrated` status, two-sided `[floor, ceiling]` export, and per-feature LOO checks.

## 1.1.0 - 2026-12-19

- **Empirical Peer `.tex` Source Fingerprinting & Anti-Over-Steering Engine (`aw_lint/tex_fingerprint.py`, `AW701`–`AW710`)**:
  - Added a 23-feature section-scoped LaTeX `.tex` structural extractor (`Abstract`, `Introduction` + `Contributions`, `Related Work`, `Method/Theory`, `Experiments`, `Discussion`) supporting `.tex` projects, unpacked arXiv directories (`00README` aware), and bounded `.tar.gz`/`.gz` e-print archives (`--peer-tex-dir` / `--peer-fingerprint`).
  - Added small-$K$ ($K=3\text{--}15$) zero-inflation-safe order-statistic + exposure-adjusted Gamma-Poisson outlier detection with **Leave-One-Out (LOO) peer self-calibration** (`author_choice` downgrade when real peers are split) so empirical peer `.tex` distributions dynamically override generic static profile allowances per section (`AW710`) and emit 4-part qualitative editorial directives.
  - Added section-aware static anti-over-steering guardrails (`AW701` Abstract symbolic/asymptotic math & OpenReview plain-text safety while exempting standard statistical idioms like `$t$-statistic`; `AW702` Introduction `\paragraph`/bold-pseudo-heading tofu-chopping, line-1 headings, and repeated `Why...` chains; `AW703` Introduction `(Q1)/(Q2)` & rhetorical-question spam; `AW704` mid-sentence `\textbf{...}` phrase highlighting & `Takeaway` callout boxes; `AW705` promotional marketing adjectives in theorem optional titles) plus `--compare` **total scaffolding mass anti-displacement tracking**.

## 1.0.0 - 2026-12-18

- **Consolidated 4-Skill Suite**: Expanded `ChaoanLi/academic-writing` into a self-contained four-skill suite (see [`MIGRATION.md`](MIGRATION.md)):
  - [`academic-writing`](skills/academic-writing/SKILL.md): Mathematical/statistical/ML exposition, figure/table craft, structural triage, and hardened `aw_lint`.
  - [`paper-workbench`](skills/paper-workbench/SKILL.md): Offline single-file **Interactive HTML Categorized Diff & R&R Workbench** (`build_review_html.py`, `validate_html.py`, `apply_decisions.py`, `latexdiff_runner.py`) with KaTeX rendering, 3-part rationale cards (`why`, `evidence_basis`, deterministic downstream `consequences`), browser `decisions.json` export, SHA-256 context-anchored patching, declared-delta verification, and point-by-point `response_letter.tex` generation.
  - [`paper-rigor`](skills/paper-rigor/SKILL.md): Decimal-exact `number_trace.py` (coincidental-match $p_{\text{coinc}}$ specificity scoring + `trace.json` row/column selector verification + LaTeX macro emission), data-first figure verification, and statistical quantifier/estimand checks (replacing legacy `paper-audit`).
  - [`code-release`](skills/code-release/SKILL.md): AST/tokenizer `release_audit.py` (`CR101`–`CR204` mapped to **JASA ACS Reproducibility** & **NeurIPS Checklists**) and hardened double-blind `anonymize_code.py` (tracked-only default, symlink block, `.ipynb`/Office XML/image/PDF Info+XMP leak scanning; replacing legacy `academic-code-release`).
- **Hardened `aw_lint` & Evidence Parity Engine (`--compare`)**:
  - Separated bibliographic `CITE_TOK` from cross-reference `XREF_TOK`; fixed `\\[2pt]` linebreak handling before `\[...\]`; preserved `95\%` units, `\{...\}` math delimiters, `\sin x` vs. `\sinx` control-sequence spacing, and full `\newcommand`/`\def` macro bodies.
  - Added display-equation order checks, empirical decimal sequence & `tabular` row-binding checks, logical/quantifier parity (`sufficient` vs. `necessary`, `pointwise` vs. `uniform`), advisory `hedge_shifts`, `--declared-deltas` verification, `git:<rev>:<path>` comparison support, CommonMark fence & currency-safe Markdown math lexing, footnote-isolated sentence length checks, dialect-aware `biblatex` (`\parencite` $\rightarrow$ `\textcite`) vs. `natbib` (`\citep` $\rightarrow$ `\citet`) grammar checks, and vendored standalone packaging (`tools/sync_vendor.py`).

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
