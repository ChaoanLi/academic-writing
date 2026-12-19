# AGENTS.md — Four-Skill Academic Manuscript & Reproducibility Protocol (`academic-writing`)

When editing, reviewing, or auditing a mathematical, statistical, UQ, econometrics, or ML manuscript with this repository's four skills (`academic-writing`, `paper-workbench`, `paper-rigor`, `code-release`), follow these rules:

1. **Calibrate to Matched Peer `.tex` Norms Before Editing (`--peer-tex-dir`)**:
   - Pass $K=5..10$ recent target-venue `.tex` bundles to `audit_manuscript.py --peer-tex-dir reviews/peers/tex_src` so section-level expectations (Abstract `$...$` density, Introduction `\paragraph` subheadings, rhetorical question marks) reflect real published papers rather than generic templates.
2. **Preserve Claims, Numbers, Quantifiers, and Citations (`L0–L5` Ratchet)**:
   - Prose clarity edits (`L3–L4`) must never alter theorem quantifiers (`for all` vs `for some`, `uniformly` vs `pointwise`), empirical numbers, or citation keys (`aw_lint/evidence.py`, `aw_lint/ratchet.py`).
   - Synthesize Related Work by **Assumption/Mechanism School** (`AW815`), anchor contribution bullets to `\Cref` / `Table~\ref` (`AW801`, `AW816`), and align causal verbs strictly with the study's identification design (`AW817`, `number_trace.py --design`).
3. **Interactive Visual Diff Workbench (`paper-workbench`)**:
   - Present proposed manuscript edits and R&R responses in a single-file offline `workbench.html` (`build_review_html.py`, supporting `aw.review/1` and `aw.review/2` with structural `crosswalk`) rather than scattering blind prose patches.
4. **Reproducible, Non-Toy Code Release (`code-release`)**:
   - Verify per-library RNG seeding (`random`, `numpy`, `torch`, `R` tracked separately under `CR104`), reconcile 6 hyperparameters between `.tex` and code (`CR108`), and eliminate silent `except: pass` / synthetic dummy fallbacks (`CR109`), scratch `*_v2_final*` scripts (`CR110`), filler comments (`CR111`), and dead README badges (`CR205`).
