> [!IMPORTANT]
> **Unified into [`ChaoanLi/PaperArsenal`](https://github.com/ChaoanLi/PaperArsenal)** — All 4 skills in `academic-writing` (`academic-writing`, `paper-workbench`, `paper-rigor`, `code-release`) plus `peer-anchor` and the autonomous research engine (`arsenal top` SSH TUI, `arsenal serve`, and Socratic onboarding) are now actively maintained in a single flagship repository: **[github.com/ChaoanLi/PaperArsenal](https://github.com/ChaoanLi/PaperArsenal)** · **[Interactive Showcase](https://chaoanli.github.io/PaperArsenal/)**.

<div align="center">

<img src="assets/banner.svg" alt="academic-writing: manuscript exposition, interactive HTML revision workbench, scientific rigor, and JASA/NeurIPS code reproducibility" width="880">

<br>

[![CI](https://github.com/ChaoanLi/academic-writing/actions/workflows/ci.yml/badge.svg)](https://github.com/ChaoanLi/academic-writing/actions/workflows/ci.yml)
&nbsp;[![version](https://img.shields.io/badge/version-1.5.0-1f5c4b?style=flat-square)](CHANGELOG.md)
&nbsp;[![skills](https://img.shields.io/badge/skills-4_standalone_modules-1f5c4b?style=flat-square)](#four-skills-in-one-suite)
&nbsp;[![license](https://img.shields.io/badge/license-MIT-1f5c4b?style=flat-square)](LICENSE)
&nbsp;![python](https://img.shields.io/badge/python-3.10%2B_%C2%B7_stdlib_only-334155?style=flat-square)

**English** · **[简体中文](README.zh-CN.md)** · **[CI-Verified Capabilities](CAPABILITIES.md)** · **[Agent Protocol (`AGENTS.md`)](AGENTS.md)** · **[Lifecycle Overhaul Playbook](docs/LIFECYCLE_OVERHAUL_PLAYBOOK.md)** · **[6-Layer Ratchet & Constraint Book](docs/LAYERED_WRITING_CONSTRAINTS.md)** · **[Interactive Workbench Demo](docs/demo/review.html)** · **[Migration Guide](MIGRATION.md)**

</div>

Write, verify, revise, and release **mathematics, statistics, uncertainty quantification (UQ), and machine learning** manuscripts (`.tex` & `.md`) with traceable evidence and author-controlled changes.

```bash
# Install the full 4-skill suite (Claude Code, Codex, Antigravity, Cursor, Windsurf, Gemini CLI)
npx skills add ChaoanLi/academic-writing -g

# Or install any single skill standalone (zero cross-folder runtime dependencies)
npx skills add ChaoanLi/academic-writing -g --skill paper-workbench
```

[Four Skills](#four-skills-in-one-suite) · [Interactive HTML Workbench](#interactive-html-review--rr-workbench) · [Verified Before/After](#verified-before--after-examples) · [CLI & Evidence Gate](#cli-auditors-and-evidence-parity-gate) · [Companion Positioning Repo (`peer-anchor`)](#companion-repository-venue-positioning--peer-comparison)

---

## Four skills in one suite

Every skill under [`skills/`](skills/) vendors its own zero-dependency Python 3.10+ standard-library runtime, so you can install the entire suite or pick a single workflow:

| Skill | Purpose & What It Replaces | Auto-Invoke | Primary CLI / Artifact |
| :--- | :--- | :---: | :--- |
| **[`academic-writing`](skills/academic-writing/SKILL.md)** | Mathematical/statistical exposition, Princeton Z-Lab figure/table craft, notation & proof-roadmap triage, and LaTeX/Markdown linting (`aw_lint`) | Yes | `audit_manuscript.py` (`--compare`, `git:HEAD:main.tex`) |
| **[`paper-workbench`](skills/paper-workbench/SKILL.md)** | Categorized **single-file offline HTML diff & Revise-and-Resubmit (R&R) workbench** with KaTeX math, 3-part rationale cards, JSON decision export, SHA-256 context-anchored patching, `response_letter.tex`, and `latexdiff` *(replaces `paper-revision`)* | Yes | `build_review_html.py` $\rightarrow$ [`docs/demo/review.html`](docs/demo/review.html) $\rightarrow$ `apply_decisions.py` |
| **[`paper-rigor`](skills/paper-rigor/SKILL.md)** | Decimal-exact numerical provenance (`number_trace.py` with coincidental-match $p_{\text{coinc}}$ scoring + `trace.json` selector verification), data-first figure-to-text checks, and code-to-paper / statistical quantifier verification *(replaces `paper-audit`)* | Yes | `number_trace.py` (`--manifest trace.json`, `--emit-macros`) |
| **[`code-release`](skills/code-release/SKILL.md)** | **JASA ACS Reproducibility** + **NeurIPS Checklist** codebase audit (`CR101`–`CR204`: relative paths, RNG seeds, pinned deps, math-Unicode-safe comment check, Figure/Table script mapping) and hardened double-blind `.zip` bundler *(replaces `academic-code-release`)* | Explicit only (`disable-model-invocation: true`) | `release_audit.py` & `anonymize_code.py` |

---

## Interactive HTML review & R&R workbench

Reviewing 20 manuscript edits one by one in chat loses global structure and makes mathematical diffs painful to read. `paper-workbench` compiles proposed edits and reviewer responses (`ED-1`, `AE-1`, `R1-2`) into a **single-file, CSP-hardened offline HTML page** ([`docs/demo/review.html`](docs/demo/review.html)):

```text
review.json (aw.review/1) ──► build_review_html.py ──► review.html (KaTeX + Raw LaTeX Diff + Category/Reviewer Tabs)
                                                               │
      response_letter.tex + receipt.json ◄── apply_decisions.py ◄── decisions.json (Author Accept / Reject / Notes)
```

- **Categorized & Reviewer-Linked**: Filter across `Evidence & Claims`, `Math & Proofs`, `Structure`, `Figures & Tables`, `Citations`, and `Prose Polish`, or click any referee ID (`AE-1`, `R1-2`) to verify disposition coverage.
- **Intact Math Rendering + Raw Diff Toggle**: Tokenizes `$...$`, `\[...\]`, and `align` blocks as intact atoms so partial TeX is never fed to KaTeX (`trust: false`), with a one-click toggle to raw monospace LaTeX diffs.
- **Three-Part Rationale + Auto-Scanned Ripple Effects**: Every card explains **① Why Change**, **② Evidence Basis**, and **③ Downstream Consequences** (automatically scanning project `.tex` files for other occurrences of modified numbers or `\label` cross-references).
- **Cryptographic Context-Anchored Application**: `apply_decisions.py` verifies `review_sha256`, refuses fuzzy matches, checks `requires`/`conflicts`, runs `aw_lint --compare` against declared deltas *before* writing atomically to disk, and compiles `response_letter.tex`.

---

## Verified before / after examples

`academic-writing` strictly separates **editorial cleanup** (zero evidence drift) from **scientific claim revision** (explicitly declared and approved evidence deltas).

### Example A — Strict evidence-locked prose edit (`--compare` passes with 0 diffs)

> **Before**:
> ```latex
> It is worth noting that in computer experiments, calibration plays a pivotal role
> in estimating $\theta \in \Theta$ \cite{wahba1990spline}; moreover, under Assumptions 1--3,
> empirical coverage is 0.938 over 500 replications.
> ```
>
> **After** *(throat-clearing, non-statistical `pivotal`, and semicolon connector removed; every citation, math token, logical qualifier, and number preserved)*:
> ```latex
> In computer experiments, calibration estimates $\theta \in \Theta$ \cite{wahba1990spline}.
> Under Assumptions 1 to 3, empirical coverage is 0.938 over 500 replications.
> ```

Running `python skills/academic-writing/scripts/audit_manuscript.py --compare before.tex after.tex --strict` verifies **0 inventory or positional changes** across citations, math tokens, numeric literals, table bindings, macros, and logical qualifiers.

### Example B — Diagnostic triage & declared-delta scientific revision (`paper-workbench`)

When a draft overclaims beyond its data (*"universally dominates under heavy-tailed noise with nominal 0.950 coverage"* when `results/coverage.csv` row 4 reports `0.938` under variance-matched Student-$t_4$), `academic-writing` refuses to smooth over the gap:
- Emits a **`[Triage / Evidence & Claims]`** proposal in `review.json` declaring `numeric_literals: {"-": ["0.950"], "+": ["0.938"]}` tied to `results/coverage.csv` (`method=plug_in, setting=t4, n=200`), or proposes a minimal variance-matched sensitivity check ($\nu \in \{3, 5, 10, \infty\}$ scaled by $\sqrt{(\nu-2)/\nu}$).

Full walkthroughs are in [`examples/before-after-walkthrough.md`](examples/before-after-walkthrough.md).

---

## What `aw_lint` checks vs. what you decide

| Automated Checks (`aw_lint`, `number_trace`, `release_audit`) | Author-Controlled Decisions (`paper-workbench` `[Triage]`) |
| :--- | :--- |
| Heading fragmentation (`AW301`), lonely subsections (`AW302`), meta-narration (`AW303`) | Choosing whether to **narrow an over-broad claim (0 new runs)** or **run a targeted patch experiment** |
| AI buzzwords (`AW201`—exempting *pivotal quantity*), contrastive clichés (`AW202`), coined Title-Case labels (`AW206`) | Resolving colliding mathematical symbols across main text and appendices |
| Unanchored *"under mild conditions"* (`AW204`), unbacked *"commonly assumed"* (`AW209`), contractions (`AW208`) | Verifying theorem proof correctness and extracting standalone lemmas (`AW501`–`502`) |
| Dialect-aware `\citep`/`\parencite` subject grammar & citation spacing (`AW210`), symbol-start sentences (`AW401`), prose quantifiers (`AW402`) | Deciding reasoned dispositions (`Agree`, `Scope`, or `Decline with Evidence`) on referee requests |
| Vertical table rules (`AW601`), journal raster figures (`AW602`), telegraphic captions (`AW603`), unreferenced or bare-float sections (`AW604`–`605`) | Approving any intentional numeric, formula, or scope delta in `decisions.json` |
| **Section-aware anti-over-steering & peer `.tex` calibration (`AW701`–`AW710`)**: Abstract symbolic/asymptotic math overload, Intro `Why...` subheading / bold-label fragmentation, `(Q1)/(Q2)` rhetorical question spam, mid-sentence `\textbf{...}` highlighting, promotional theorem titles, and small-$K$ matched-peer `.tex` cohort outlier overrides (`--peer-tex-dir`) + anti-displacement scaffolding mass | Deciding when a genuine reader need justifies keeping an unusual structural choice |
| **Six-layer (`L0`–`L5`) craft & monotonic ratchet (`AW801`–`AW814`, [`docs/LAYERED_WRITING_CONSTRAINTS.md`](docs/LAYERED_WRITING_CONSTRAINTS.md))**: Main-vs-Appendix theorem restatement drift (`AW804` $\rightarrow$ `thmtools` `restatable`), unanchored Contribution bullets (`AW801`), `we prove` without proofs (`AW802`), defensive disclaimer diffusion (`AW803`), unused assumptions & zombie notation (`AW805`–`AW807`), antagonistic Reviewer-2 citations (`AW808`), label-only captions & unlabeled `\pm` (`AW809`–`AW810`), negative `\vspace`/`\baselinestretch` hacks & double-blind URL leaks (`AW812`–`AW814`) | Issuing a signed `--reopen-tickets` decision when intentionally modifying a lower-layer claim or notation |
| Contextual `--compare` & `--ratchet-verify` parity (per-theorem scoped quantifiers, citations, labels, math tokens & display order, `%` units, macro bodies, `tabular` row bindings, protected text, `A -> B -> A` oscillation guard) | Confirming JASA ACS / NeurIPS reproducibility checklists (`CR101`–`CR204`) and double-blind `.zip` release |

---

## Venue profiles and descriptive reference baseline

Thresholds live in [`skills/academic-writing/assets/profiles.json`](skills/academic-writing/assets/profiles.json) (`stats-journal`, `math-journal`, `ml-conference`, `supplement`, `proposal`, `snippet`). Default `stats-journal` thresholds are informed by an anonymized descriptive sample of 13 full-text LaTeX manuscripts (**100,188 prose words**) in mathematical statistics and uncertainty quantification (*AoS*, *JASA*, *Biometrika*, *JMLR*, *SIAM/ASA JUQ*; extracted with `aw_lint 0.2.0`, see [`benchmarks/README.md`](benchmarks/README.md)):

| Metric | Corpus paper-level median (IQR) | Corpus pooled rate | `stats-journal` review trigger |
| :--- | :--- | :--- | :--- |
| **Prose words per heading** | **355.9** (236.1–453.6) | 314.1 | `< 250` words/heading |
| **Manuscripts with `0` `\subsubsection`s** | **10 of 13** (77%) | — | Any `\subsubsection` |
| **Prose semicolons per 1,000 words** *(excl. citation lists)* | **2.33** (1.73–3.61) | 2.90 | `> 4.00` / 1k words |
| **Em-dashes per 1,000 words** | **0.00** (0.00–0.00; 0 in 10/13 papers) | 0.08 | `> 0.50` / 1k words |
| **Mean sentence length (words)** | **15.5** (14.6–17.0) | — | Individual sentence `> 42` words |

---

## Installation

### Skills CLI (Claude Code, Codex, Antigravity, Cursor, Windsurf, Gemini CLI)
```bash
npx skills add ChaoanLi/academic-writing -g
```

### Claude Code Plugin Marketplace
```text
/plugin marketplace add ChaoanLi/academic-writing
/plugin install academic-writing@academic-writing
```

### Manual Copy (macOS / Linux / Windows PowerShell)
Copy any or all folders under [`skills/`](skills/) (`academic-writing`, `paper-workbench`, `paper-rigor`, `code-release`) into `~/.agents/skills/` or `~/.claude/skills/`.

---

## CLI auditors and evidence-parity gate

```bash
# 1. Audit a multi-file LaTeX manuscript (optionally calibrating directly against K=5..10 matched accepted peer .tex sources!)
python skills/academic-writing/scripts/audit_manuscript.py main.tex --profile stats-journal --follow-inputs
python skills/academic-writing/scripts/audit_manuscript.py main.tex --profile ml-conference --follow-inputs --peer-tex-dir reviews/peers/tex_src --venue ICML

# 2. Phase-I Zero-Sunk-Cost Overhaul Diagnosis & Structural Crosswalk (before locking Phase-II L0..L5 ratchet!)
python skills/academic-writing/scripts/audit_manuscript.py main.tex --follow-inputs --overhaul-diagnose
python skills/academic-writing/scripts/audit_manuscript.py archived_v0.tex main.tex --follow-inputs --crosswalk

# 2b. Compare working tree against Git HEAD, or lock lower layers across L0..L5 editing passes
python skills/academic-writing/scripts/audit_manuscript.py --compare git:HEAD:main.tex main.tex --follow-inputs --strict
python skills/academic-writing/scripts/audit_manuscript.py main.tex --follow-inputs --ratchet-init .aw_ratchet.json --peer-tex-dir reviews/peers/tex_src
python skills/academic-writing/scripts/audit_manuscript.py main.tex --follow-inputs --ratchet-verify .aw_ratchet.json --layer L4 --ratchet-advance

# 3. Build & validate an interactive HTML review / R&R workbench, then apply exported decisions
python skills/paper-workbench/scripts/build_review_html.py reviews/review.json --project-root . --out reviews/review.html
python skills/paper-workbench/scripts/validate_html.py reviews/review.html
python skills/paper-workbench/scripts/apply_decisions.py reviews/review.json reviews/decisions.json --project-root . --apply

# 4. Trace manuscript numbers against result CSV/JSON outputs
python skills/paper-rigor/scripts/number_trace.py main.tex --results ../code/results --follow-inputs

# 5. Audit research codebase for JASA ACS / NeurIPS reproducibility & build leak-checked anonymous .zip
python skills/code-release/scripts/release_audit.py ../code --paper main.tex --profile jasa-acs
python skills/code-release/scripts/anonymize_code.py ../code reviews/code_supplement.zip --forbid "UniversityName"
```

---

## Companion repository: venue positioning & peer comparison

Once your manuscript is clear, verified, and reproducible, benchmark how it stands against **real accepted papers or funded awards** at your target venue:

- **[`ChaoanLi/peer-anchor`](https://github.com/ChaoanLi/peer-anchor)** — Peer-anchored comparative positioning, deterministic Venue Taste Cards, editorial/desk-reject veto checks, and iterative revision bottleneck tracking across **Statistics/Math/UQ journals** (*AoS*, *JASA*, *Biometrika*, *Technometrics*, *SIAM/ASA JUQ*, *JMLR*), **ML conferences** (*ICLR*, *NeurIPS*, *ICML*, *AISTATS*), and **funding programs** (*NSF DMS / CISE*, *NIH*). Exports bottlenecks directly in `aw.review/1` format for `paper-workbench`.

## Ethics, acknowledgments, and license

This suite is an editorial, verification, and reproducibility aid for human researchers—never a tool to fabricate results or evade venue AI-disclosure policies. Always comply with your target venue's disclosure rules.

- **Exposition & visual sources**: Terence Tao, Donald E. Knuth, Paul R. Halmos, Scott Aaronson, Simon Peyton Jones, Zachary C. Lipton, and Zhuang Liu Lab @ Princeton University ([writing-guide](https://github.com/zlab-princeton-internal/writing-guide), [figure-guide](https://github.com/zlab-princeton-internal/figure-guide)).
- **Reproducibility & workflow inspirations**: [JASA Reproducibility Guide](https://jasa-acs.github.io/repro-guide/), [NeurIPS Paper Checklist](https://neurips.cc/public/guides/PaperChecklist), Geoffrey Litt's interactive diff-review paradigm ([explain-diff-html](https://github.com/malav2110/explain-diff-html)), Claes Bäckman's [AI-research-feedback](https://github.com/claesbackman/AI-research-feedback), [AIScientists-Dev/academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer), and [blader/humanizer](https://github.com/blader/humanizer).

Released under the [MIT License](LICENSE). Cite via [`CITATION.cff`](CITATION.cff).
