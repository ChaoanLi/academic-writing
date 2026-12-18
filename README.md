<div align="center">

<img src="assets/banner.svg" alt="academic-writing: mathematical exposition, evidence-locked revision, and structural triage for LaTeX and Markdown papers" width="880">

<br>

[![CI](https://github.com/ChaoanLi/academic-writing/actions/workflows/ci.yml/badge.svg)](https://github.com/ChaoanLi/academic-writing/actions/workflows/ci.yml)
&nbsp;[![version](https://img.shields.io/badge/version-0.3.0-1f5c4b?style=flat-square)](CHANGELOG.md)
&nbsp;[![license](https://img.shields.io/badge/license-MIT-1f5c4b?style=flat-square)](LICENSE)
&nbsp;![python](https://img.shields.io/badge/python-3.10%2B_%C2%B7_stdlib_only-334155?style=flat-square)
&nbsp;![formats](https://img.shields.io/badge/formats-LaTeX_%C2%B7_Markdown-475569?style=flat-square)

**English** · **[简体中文](README.zh-CN.md)**

</div>

```bash
npx skills add ChaoanLi/academic-writing -g
```

[Claude Code](#claude-code) · [Codex](#codex) · [Antigravity & Cursor](#antigravity-cursor-and-manual-install) · [CLI Auditor](#cli-auditor-and-evidence-lock-gate) · [Copy-Paste Prompts](#try-it--copy-paste-prompts)

**No terminal?** Open [`skills/academic-writing/SKILL.md`](skills/academic-writing/SKILL.md), copy it into ChatGPT or Claude.ai, and paste your `.tex` or Markdown draft underneath.

---

## Why we built this

AI-assisted drafts in mathematics, statistics, uncertainty quantification, and machine learning tend to fail in two ways that are exhausting to read:

1. **Surface "AI-slop" fatigue**: spawning a subheading or `- **Bold Label**:` bullet every 100 words, coining pompous Title-Case nouns (*"Dual-Stage Synergistic Calibration Paradigm"*), stitching clauses with semicolons and em-dashes, cycling synonyms for formal objects (`estimator → approach → procedure → framework`), and burying the main point under defensive throat-clearing (*"It is worth noting that while our method does not claim to universally..."*).
2. **Polishing structural mud into velvet**: general-purpose "humanizers" are built for blogs and marketing. Run one on a technical manuscript and it flattens statistical qualifiers (`asymptotically pivotal`, `pointwise in \theta`, `suggests` vs. `proves`), silently alters formulas or citations, and papers over colliding symbols, 80-line unmapped proofs, or untested empirical claims with confident filler.

`academic-writing` combines **mathematical exposition and visual-presentation rules** (synthesized from Terence Tao, Paul Halmos, Donald Knuth, Scott Aaronson, and Princeton Z-Lab's writing and figure guides, calibrated against a 100k-word LaTeX corpus in mathematical statistics and UQ) with a **diagnostic triage workflow** and a **zero-dependency LaTeX/Markdown linter (`aw_lint`)**. When a passage cannot be written plainly without hand-waving, the skill stops smoothing over it and flags whether you actually need to **rename colliding notation**, **modularize a proof**, **redesign an unreadable figure/table**, **narrow an over-broad claim (0 new runs)**, or **run a variance-matched stress check**.

## Ethics and disclosure

This is an editorial and structural diagnostic aid for human readers. It never fabricates experimental numbers, theorems, sufficient conditions, or citations, and it is **not** designed to evade AI-use detection or venue disclosure policies. Always follow the AI-assistance disclosure rules of your target journal or conference.

---

## See it work

> [!CAUTION]
> **Before** *(typical AI-assisted LaTeX draft)*:
>
> `\subsubsection{The Dual-Stage Synergistic Calibration Paradigm}`
> It is worth noting that computer model calibration plays a pivotal role in modern uncertainty quantification — moreover, delving into discrepancy projection sheds light on complex physical dynamics `\cite{wahba1990spline,santner2003design}`. `$x_i$` denotes the design point, and `$m$` denotes the Sobolev smoothness; furthermore, we run `$m$` simulator evaluations. It is important to emphasize that while our approach does not universally dominate under arbitrary heavy-tailed noise, under mild regularity conditions our simulations prove that the framework is robust and insensitive to `$\lambda$`.

> [!TIP]
> **After** *(calibrated `stats-journal` prose — cohesive, epistemic-locked, citations & math intact)*:
>
> In computer experiments, calibration estimates unknown simulator parameters `$\theta \in \Theta$` from noisy physical observations `\cite{wahba1990spline,santner2003design}`. Let `$x_1,\ldots,x_n \in \Omega$` denote the physical design points, let `$m > d/2$` denote the Sobolev smoothness of `$\mathcal{H}$`, and let `$N$` denote the number of simulator runs. Projecting the nonparametric regression estimator onto the simulator manifold separates smoothing error from parametric curvature. Under the Gaussian and Student-`$t$` settings in Section~5, the plug-in estimator maintains empirical coverage near the nominal `0.95` level when `$\lambda$` is selected by generalized cross-validation.

> [!IMPORTANT]
> **Diagnostic Triage** *(surfaced automatically alongside the edit — never swept under the rug)*:
> - **`[Notation]`**: Symbol `$m$` collided in the same scope (Sobolev smoothness vs. simulator run count); proposed `$N$` for simulator runs.
> - **`[Statement Placement]`**: `"under mild regularity conditions"` had no anchor in the body text; replace with `Under Assumptions 1--3` if proved there.
> - **`[Empirical Evidence]`**: The draft claimed universal robustness and `$\lambda$`-insensitivity, whereas Section 5 only tests GCV-selected `$\lambda$`. Scoped the sentence to reported evidence (**0 new runs**). If `$\lambda$`-insensitivity is an intended claim, add a sensitivity check over `$\lambda / \hat{\lambda}_{\mathrm{GCV}} \in \{0.25, 0.5, 1, 2, 4\}$`.

Full multi-paragraph and proof walkthroughs are in [`examples/before-after-walkthrough.md`](examples/before-after-walkthrough.md).

---

## How it works

<div align="center">
<img src="assets/workflow.svg" alt="Five-stage workflow: Scope & Profile, Lexical Pre-Check, Structural Triage, Epistemic Edit, and Parity Gate" width="880">
</div>

Every edit obeys a strict **five-level decision priority** (a lower preference never overrides a higher constraint):

1. **Mathematical and evidentiary truth**: preserve quantifier order ($\forall\exists$ vs. $\exists\forall$), pointwise vs. uniform scope, sufficient vs. necessary conditions, formulas, numbers, citations, and uncertainty (`may`, `suggests`, `with probability tending to one`).
2. **Protected text and venue conventions**: leave `% aw:protect-begin ... % aw:protect-end` coauthor blocks untouched; adapt heading density to the venue profile (`stats-journal` vs. `ml-conference`).
3. **Argument architecture and reader orientation**: interpret assumptions right after stating them, open substantial proofs with a verified stage outline, and escalate structural or empirical gaps to `[Triage]`.
4. **Sentence clarity and referential consistency**: repeat one exact noun for each formal object (no synonym cycling) and use deductive links (`Therefore`, `Thus`, `Specifically`, `However`).
5. **Quantitative lint metrics as smoke detectors only**: never chop up valid math sentences or trade one tic for another just to hit a target number.

---

## What changes: 16 high-friction academic patterns

| # | Pattern | Typical AI draft | Calibrated scholarly prose |
|---:|---|---|---|
| 1 | **Outline fragmentation** (`AW301`) | `\subsubsection` + bold bullets every 90 words | Cohesive subsections (~300–460 words/heading in journals) connected by causal topic sentences |
| 2 | **Coined Title-Case jargon** (`AW206`) | *the Dual-Regime Variance-Regularized Paradigm* | Standard lowercase terms (*the penalized least-squares estimator*); at most one central coined name per paper |
| 3 | **Synonym cycling** | *estimator → approach → procedure → framework* | Fixed technical referent (*the plug-in estimator `$\hat{\theta}_n$`* throughout) |
| 4 | **Semicolon & em-dash chains** (`AW101`–`103`) | Clauses glued by `; moreover,` and `—` dashes | Periods between full clauses; `;` reserved for citations and parallel math cases; near-zero em-dashes |
| 5 | **Defensive throat-clearing** (`AW204`) | *It is worth noting that while we do not universally...* | Claim first, exact scope second (*Under Assumptions 1--2, Theorem 1 establishes...*) |
| 6 | **Epistemic inflation** | Turning simulation results into *proves universal robustness* | Verb matched to evidence (*maintains empirical coverage near 0.95 across Settings 1--3*) |
| 7 | **Over-stripping statistical terms** | Flagging *pivotal quantity* or *statistically significant* as buzzwords | Exempts formal terms of art; reserves *significant(ly)* for stated hypothesis tests |
| 8 | **Symbol-initial sentences** (`AW401`) | `$x_i$ denotes the input. $\forall f \in \mathcal{H}$, ...` | `Here $x_i$ denotes the input. For every $f \in \mathcal{H}$, ...` (Knuth–Halmos grammar) |
| 9 | **Disorienting proofs** (`AW501`–`502`) | 80 lines of silent `align*` inequalities starting with `Let \epsilon > 0` | Verified 3-step outline + constant-selection order at top; mechanisms named per non-trivial bound |
| 10 | **Unattributed lemmas** | Mixing classical facts and adapted bounds without lineage | Explicit `[Lemma 3.9 of \cite{...}]` (borrowed), `[Adapted from ...]` (with change stated), or new |
| 11 | **Citation dumping & broken `\citep` grammar** (`AW210`) | `\citep{wahba1990} show that...` or `model\citep{...}` | `\citet{wahba1990} show that...` (passes the citation-removal test); `model~\citep{...}` grouped by mechanism |
| 12 | **Heading echo & meta-narration** (`AW303`) | *In this section, we discuss complexity. The table below shows...* | Lead directly with the complexity bound or the substantive numerical finding |
| 13 | **Contractions & unbacked "commonly assumed"** (`AW208`–`209`) | *It's commonly assumed that... We don't need...* | Full verb forms (*it is*, *do not*); every *"commonly assumed"* claim backed by an in-sentence `\cite` |
| 14 | **Vertical table lines & false precision** (`AW601`) | `\begin{tabular}{|l|c|}` with `83.4217%` noise | `booktabs` (`\toprule`/`\midrule`/`\bottomrule`, zero vertical lines) and meaningful decimal places |
| 15 | **Blurry raster plots & web-card diagrams** (`AW602`) | `.png` exports, tiny bold labels, gray `#64748b` cards | Vector `.pdf` exports (or HTML → headless Chrome PDF + `pdfcrop`), pure-black borders, 100%-zoom caption-sized Arial/Helvetica, round Y-ticks |
| 16 | **Telegraphic captions & orphan floats** (`AW603`–`605`) | `\caption{Results.}` or a subsection containing only a bare table | **Self-Contained Skim Test**: substantive `\captionsetup{font=footnotesize}` captions, every float `\ref`-linked, honest failure-case analysis |

---

## Try it — copy-paste prompts

### 1. Revise a journal section without losing formulas or citations
```text
Use academic-writing (profile: stats-journal) to revise sections/intro.tex and sections/method.tex.
Keep my line-per-sentence formatting for clean Git diffs, preserve every citation and macro,
and list any notation or assumption gaps under [Triage] instead of guessing.
```

### 2. Make a dense mathematical proof readable
```text
Use academic-writing to audit and reorganize the proof of Theorem 2 in appendix_proofs.tex.
Do not change any mathematical steps or rates: add a verified stage outline at the start of the proof,
flag any local symbols that collide with global notation, and suggest where a standalone lemma would help.
```

### 3. Diagnose a shaky simulation or discussion section ("narrow vs. patch experiment")
```text
This simulation discussion feels defensive and hard to read. Use academic-writing to make the prose
direct and exact. Wherever a claim goes beyond what Table 2 actually tests, tell me whether I should
(a) narrow the wording (0 new runs) or (b) run one minimal, variance-matched stress check.
```

### 4. Edit a page-constrained ML conference paper while protecting coauthor text
```text
Use academic-writing with profile ml-conference on paper.tex. Keep functional \paragraph{} headers
in Experiments, and do not touch any block wrapped in % aw:protect-begin ... % aw:protect-end.
```

### 5. Audit figures, tables, captions, and citation grammar before submission
```text
Use academic-writing (including references/figures-and-tables.md) to audit all figures, tables,
captions, and citations in main.tex (--follow-inputs). Check the Self-Contained Skim Test for
captions, flag vertical table lines or raster .png figures, fix \citet vs. \citep grammar,
and remind me of any raw .tex cleanup needed before arXiv upload.
```

### 6. Review-only diagnosis (leave files untouched)
```text
Run academic-writing in review-only mode on main.tex (--follow-inputs). Report the top prose,
notation, proof-orientation, float/caption, and claim-evidence issues with file:line locations. Do not edit files.
```

---

## Venue profiles and descriptive reference corpus

Structural norms differ between a 35-page *Annals of Statistics* paper and a 9-page *ICML* submission. All thresholds live in [`skills/academic-writing/assets/profiles.json`](skills/academic-writing/assets/profiles.json):

| Profile | Target venues & use cases | Heading & structure policy |
| :--- | :--- | :--- |
| `stats-journal` *(default)* | *Annals of Statistics*, *JASA*, *Biometrika*, *JRSS-B*, *JMLR* | Continuous multi-paragraph subsections; flags `\subsubsection` and decorative `\paragraph` headers |
| `math-journal` | *SIAM* journals, *SIAM/ASA JUQ*, *Bernoulli*, pure/applied math | Theorem-dependency clarity; allows run-in stage headers inside long constructive proofs |
| `ml-conference` | *NeurIPS*, *ICML*, *ICLR*, *AISTATS*, *COLT* | Allows scannable `\paragraph{Datasets.}` locators, `\subsubsection`, and bold contribution lists |
| `supplement` | Appendices and online Supplementary Materials | Allows fine-grained subheadings, standalone technical lemmas, and step-by-step algebra |
| `proposal` | NSF Project Summary/Description, NIH Specific Aims | Preserves vision framing paired with concrete feasibility evidence (`claim ↔ feasibility`) |
| `snippet` | Short pasted paragraphs in chat | Disables whole-document density ratios; returns concise edits without full-paper tables |

### Descriptive statistics from the 13-manuscript reference corpus

Default `stats-journal` review thresholds are informed by an anonymized descriptive sample of 13 full-text LaTeX manuscripts (**100,188 prose words**) in mathematical statistics, high-dimensional inference, and uncertainty quantification (*AoS*, *JASA*, *Biometrika*, *JMLR*, *SIAM/ASA JUQ*); see [`benchmarks/README.md`](benchmarks/README.md) and [`references/style-calibration.md`](skills/academic-writing/references/style-calibration.md) for methodology and custom calibration:

| Metric (`aw_lint 0.3.0` unified lexer) | Corpus paper-level median (IQR) | Corpus pooled rate | `stats-journal` review trigger |
| :--- | :--- | :--- | :--- |
| **Prose words per heading** | **355.9** (236.1–453.6) | 314.1 | `< 250` words/heading |
| **Manuscripts with `0` `\subsubsection`s** | **10 of 13** (77%) | — | Any `\subsubsection` |
| **Prose semicolons per 1,000 words** *(excl. citations)* | **2.33** (1.73–3.61) | 2.90 | `> 4.00` / 1k words |
| **Em-dashes per 1,000 words** | **0.00** (0.00–0.00; 0 in 10/13 papers) | 0.08 | `> 0.50` / 1k words |
| **Mean sentence length (words)** | **15.5** (14.6–17.0) | — | Individual sentence `> 42` words |

---

## Installation

### Skills CLI (Claude Code, Codex, Cursor, Antigravity, Windsurf, Gemini CLI)

```bash
npx skills add ChaoanLi/academic-writing -g
```

### Claude Code (plugin marketplace)

```text
/plugin marketplace add ChaoanLi/academic-writing
/plugin install academic-writing@academic-writing
```

### Codex

```bash
npx skills add ChaoanLi/academic-writing --global --agent codex
```

### Antigravity, Cursor, and manual install

Copy the self-contained [`skills/academic-writing`](skills/academic-writing) directory into `~/.agents/skills/` (or `~/.claude/skills/`):

**macOS / Linux:**
```bash
git clone https://github.com/ChaoanLi/academic-writing.git
mkdir -p ~/.agents/skills
cp -R academic-writing/skills/academic-writing ~/.agents/skills/
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/ChaoanLi/academic-writing.git
New-Item -ItemType Directory -Force -Path "$HOME\.agents\skills" | Out-Null
Copy-Item -Recurse -Force ".\academic-writing\skills\academic-writing" "$HOME\.agents\skills\"
```

---

## CLI auditor and Evidence-Lock gate

`audit_manuscript.py` uses a unified same-length character-masking lexer (`aw_lint`, Python 3.10+ standard library only) that safely handles `\verb`, `lstlisting`, `\\[2pt]`, escaped `\$`, multi-line math, `\input`/`\include` trees, Markdown code fences, GFM tables, `% aw:protect-begin/end` blocks, and hidden white/tiny-font prompt injection (`AW901`).

```bash
# Audit a multi-file LaTeX manuscript
python skills/academic-writing/scripts/audit_manuscript.py main.tex --profile stats-journal --follow-inputs

# Audit an ML conference submission
python skills/academic-writing/scripts/audit_manuscript.py paper.tex --profile ml-conference

# Verify before/after evidence parity (citations, labels, refs, math tokens, numbers, theorem envs, protected text)
python skills/academic-writing/scripts/audit_manuscript.py --compare before.tex after.tex --strict

# Machine-readable JSON output for CI or scripts
python skills/academic-writing/scripts/audit_manuscript.py main.tex --json
```

Protect coauthor sections or suppress a single-line false positive directly in LaTeX comments:

```latex
% aw:protect-begin
The studentized contrast is an asymptotically pivotal quantity under Assumption 2.
% aw:protect-end

A single deliberate transition here. % aw-ignore: AW201
```

---

## Repository structure

| Path | Description |
| :--- | :--- |
| [`skills/academic-writing/SKILL.md`](skills/academic-writing/SKILL.md) | Core skill instructions, 5-level decision priority, task & venue routing, 4-stage workflow |
| [`skills/academic-writing/assets/`](skills/academic-writing/assets/) | Canonical `profiles.json` thresholds and `standard-terms.txt` mathematical terminology allowlist |
| [`skills/academic-writing/references/`](skills/academic-writing/references/) | Modular guides: `editorial-principles.md`, `mathematical-exposition.md`, `figures-and-tables.md`, `structural-triage.md`, `venue-and-register.md`, `style-calibration.md` |
| [`skills/academic-writing/scripts/`](skills/academic-writing/scripts/) | `audit_manuscript.py` CLI + `aw_lint/` (`lexer.py`, `rules.py`, `evidence.py`, `profiles.py`) |
| [`examples/before-after-walkthrough.md`](examples/before-after-walkthrough.md) | Synthetic walkthroughs for epistemic-locked prose, proof outlines, and variance-matched stress tests |
| [`benchmarks/`](benchmarks/) | Anonymized aggregate reference statistics (`aggregate-results.json`) and custom `.tex` corpus calibration script |
| [`tests/`](tests/) | 32 `pytest` unit, evidence-mutation, float/citation craft, multi-file traversal, and plugin packaging tests |

---

## Related skills and acknowledgments

This skill focuses on **exposition clarity and structural triage**. It pairs naturally with these sibling skills by the same author:

- **[paper-audit](https://github.com/ChaoanLi/paper-audit)**: visual figure-to-text consistency, code-to-paper parameter verification, and draft-wide redundancy auditing.
- **[paper-revision](https://github.com/ChaoanLi/paper-revision)**: journal revise-and-resubmit workflow (verbatim comment register, ordered plan, one-at-a-time approved proposals, response letter, `latexdiff`).
- **[academic-code-release](https://github.com/ChaoanLi/academic-code-release)**: organizing Python research repositories, checking paper-code alignment, and preparing anonymous reproducibility supplements.

### Inspirations and sources
- Classical mathematical & CS writing guides: Terence Tao (*Advice on Writing Papers*), Donald E. Knuth, Tracy Larrabee & Paul M. Roberts (*Mathematical Writing*), Paul R. Halmos (*How to Write Mathematics*), Scott Aaronson (*Shtetl-Optimized*), Simon Peyton Jones, and Zachary C. Lipton.
- Research-group writing & visual craft guides: Zhuang Liu Lab @ Princeton University ([zlab-princeton-internal/writing-guide](https://github.com/zlab-princeton-internal/writing-guide) and [zlab-princeton-internal/figure-guide](https://github.com/zlab-princeton-internal/figure-guide)) for self-contained figure/table captions, HTML-to-PDF academic diagram typography, citation grammar, and pre-submission polish.
- Open-source Agent Skills benchmarks: [AIScientists-Dev/academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer) (verb-evidence discipline and grant-proposal framing), [blader/humanizer](https://github.com/blader/humanizer) (general AI-tell taxonomy and task-scaled output), and [WenyuChiou/academic-writing-skills](https://github.com/WenyuChiou/academic-writing-skills) (terminology consistency).
- Descriptive LaTeX reference baseline: anonymized aggregate exposition statistics across 13 full-text LaTeX manuscripts (100,188 prose words) in mathematical statistics and uncertainty quantification.

## Development & license

```bash
python -m pytest
```

Released under the [MIT License](LICENSE).
