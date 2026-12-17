# Venue and Document-Register Profiles

Academic exposition principles (epistemic honesty, fixed technical referents, clear assumptions, readable proofs) hold everywhere, but **structural density norms vary substantially across venues and document types**. All numerical lint thresholds are defined in a single canonical configuration file: [../assets/profiles.json](../assets/profiles.json).

---

## Choosing the Right Profile

| Profile (`--profile`) | Target Venues / Contexts | Structural & Heading Strategy |
| :--- | :--- | :--- |
| **`stats-journal`** *(default)* | *Annals of Statistics*, *JASA*, *Biometrika*, *JRSS-B*, *JMLR*, *Statistica Sinica*, *Technometrics* | Favor continuous multi-paragraph exposition under `\section` and `\subsection`. Avoid `\subsubsection`, decorative `\paragraph` headers, and slide-style bullet lists. Move heavy empirical-process and remainder proofs to an Appendix or Supplement while keeping problem decompositions and illuminating short proofs in the main text. |
| **`math-journal`** | *SIAM* journals, *SIAM/ASA JUQ*, *Bernoulli*, *PTRF*, pure & applied math preprints | Prioritize explicit logical dependency order among definitions, lemmas, propositions, and theorems. Run-in `\paragraph` or italic stage headers (`\emph{Step 2: Tail separation.}`) inside long constructive proofs are welcome when they clarify stage structure. |
| **`ml-conference`** | *NeurIPS*, *ICML*, *ICLR*, *AISTATS*, *COLT*, *AAAI*, *KDD* | Tight 8–10 page two-column or conference layouts reward scannability. Run-in `\paragraph{Datasets.}`, `\paragraph{Baselines.}`, `\subsubsection`, and bold-led contribution bullets are standard and **must not** be flattened into a single wall of text. Test every heading by one question: *Does keeping this label help a time-pressed reviewer locate a setup detail or takeaway faster?* |
| **`supplement`** | Appendices and online Supplementary Materials | Fine-grained `\subsection` / `\subsubsection` organization, step-by-step algebraic derivations, standalone technical lemmas (with active assumptions recapped!), and additional simulation tables are expected. |
| **`proposal`** | NSF Project Summary / Description, NIH Specific Aims / Research Strategy | Evaluated on **vision + feasibility** rather than completed theorems alone. Keep forward-looking ambition framing (`long-term goal`, `central hypothesis`, run-in **Aim / Thrust** lead-ins) and enforce **claim $\leftrightarrow$ feasibility** pairing (attaching preliminary results, classical foundations, or fallback plans to bold aims). |
| **`snippet`** | Single pasted paragraph, abstract, or local theorem/proof edit in chat | Disables whole-document heading-density and connector-per-10k ratios so short excerpts do not trigger document-level warnings. |

---

## Automatic Inference Rules

When the user does not specify a profile:
1. If the input is a short pasted passage (< 350 words) rather than a full section or file, use `snippet`.
2. If inspecting a `.tex` project, check `\documentclass` and `\usepackage`:
   - `imsart`, `biometrika`, `jrss`, `jmlr2e`, or standard `article` targeting statistics journals -> `stats-journal`.
   - `siamart`, `siamonline`, `amsart` -> `math-journal`.
   - `neurips_*`, `icml*`, `iclr*`, `aistats*`, `IEEEtran` (conference) -> `ml-conference`.
   - Filename matching `*supp*`, `*appendix*` -> `supplement`.
3. Follow the target venue's official LaTeX template first whenever template requirements (such as required section names, structured abstracts, or numbered paragraphs) conflict with default preferences.
