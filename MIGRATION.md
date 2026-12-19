# Migration Guide (Consolidating Legacy Repositories into `academic-writing` v1.0)

Starting in **v1.0.0**, three standalone single-skill repositories have been consolidated, hardened, and upgraded inside [`ChaoanLi/academic-writing`](https://github.com/ChaoanLi/academic-writing):

| Legacy Repository | Replacement Skill in `ChaoanLi/academic-writing` | Key Engineering Upgrades in v1.0 |
| :--- | :--- | :--- |
| `ChaoanLi/paper-audit` | [`skills/paper-rigor`](skills/paper-rigor/SKILL.md) | Adds Decimal-exact `number_trace.py` (coincidental-match $p_{\text{coinc}}$ specificity scoring + `trace.json` row/col selector verification + macro generation), data-first figure verification, and statistical quantifier checks. |
| `ChaoanLi/paper-revision` | [`skills/paper-workbench`](skills/paper-workbench/SKILL.md) | Retires sequential `one-proposal-at-a-time` Markdown files in favor of a single-file offline **Interactive HTML Categorized Diff Workbench** (`build_review_html.py` + `validate_html.py`) with KaTeX rendering, 3-part rationale cards, browser JSON decision export, SHA-256 context-anchored `apply_decisions.py`, point-by-point `response_letter.tex`, and `--math-markup=whole` `latexdiff`. |
| `ChaoanLi/academic-code-release` | [`skills/code-release`](skills/code-release/SKILL.md) | Adds AST/tokenizer `release_audit.py` (`CR101`–`CR204` mapped to **JASA ACS Reproducibility** & **NeurIPS Checklists**, preserving math Unicode in docstrings) and hardened `anonymize_code.py` (tracked-only default, symlink block, Office/image/PDF Info+XMP metadata scanning). |

## Installing All Four Skills (or a Single Skill)

```bash
# Install all skills interactively or globally
npx skills add ChaoanLi/academic-writing -g

# Install a single skill standalone (every skill vendors its own zero-dependency runtime)
npx skills add ChaoanLi/academic-writing -g --skill paper-workbench
```

For venue positioning, blind peer-anchored comparison against published journal/conference papers and funded NSF/NIH awards, see the companion repository: **[`ChaoanLi/peer-anchor`](https://github.com/ChaoanLi/peer-anchor)**.
