#!/usr/bin/env python3
"""Generate the synthetic interactive HTML workbench demo at docs/demo/review.html."""
from __future__ import annotations

import hashlib
import pathlib
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
WB_SCRIPTS = REPO_ROOT / "skills" / "paper-workbench" / "scripts"
if str(WB_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(WB_SCRIPTS))

from build_review_html import build_html_string
from validate_html import validate_workbench_html


def build_synthetic_demo() -> pathlib.Path:
    fake_source = (
        "\\section{Empirical Calibration Study}\n"
        "It is worth noting that our Dual-Stage Calibration Paradigm universally outperforms "
        "baselines and achieves nominal 0.950 coverage across heavy-tailed settings.\n"
    )
    fake_sha = hashlib.sha256(fake_source.encode("utf-8")).hexdigest()

    demo_review = {
        "schema_version": "aw.review/1",
        "review_id": "demo-rr-2026",
        "project_id": "nonparametric-calibration-demo",
        "title": "Interactive Review & R&R Workbench Demo (Synthetic Manuscript)",
        "created_at": "2026-12-18T18:00:00Z",
        "mode": "revise_and_resubmit",
        "macros": {"\\E": "\\mathbb{E}", "\\Prob": "\\mathbb{P}"},
        "sources": [{"path": "sections/simulation.tex", "sha256": fake_sha, "eol": "lf"}],
        "comments": [
            {
                "id": "AE-1",
                "reviewer": "Associate Editor",
                "verbatim": "Please align the empirical coverage claim in Section 5 with Table 2 (Setting 2 reports 0.938 under Student-t noise) and clarify the role of Assumption 2.",
                "severity": "major",
            },
            {
                "id": "R1-2",
                "reviewer": "Reviewer 1",
                "verbatim": "The proof of Theorem 1 jumps directly into 40 lines of operator inequalities without stating the decomposition.",
                "severity": "minor",
            },
        ],
        "proposals": [
            {
                "id": "P-001",
                "revision": 1,
                "category": "evidence_claims",
                "severity": "major",
                "kind": "edit",
                "title": "Scope empirical coverage claim to Table 2 Setting 2 (0.938)",
                "addresses": ["AE-1"],
                "rule_ids": ["AW204", "AW206"],
                "why": "The draft claims universal dominance and nominal 0.950 coverage, whereas Table 2 row 4 reports 0.938 under Student-t(4) noise.",
                "evidence_basis": "results/coverage_summary.csv (method=plug_in, noise=t4, n=200 -> coverage=0.938)",
                "consequences": [
                    "Check Abstract line 9 so the summary matches 0.938 under Setting 2.",
                    "Updates point-by-point reply to AE-1."
                ],
                "declared_deltas": {"numeric_literals": {"-": ["0.950"], "+": ["0.938"]}},
                "risk": {"touches_math": True, "touches_numbers": True, "touches_protected": False},
                "reply_draft": "We agree and have scoped Section 5 to the tested Gaussian and variance-matched Student-$t_4$ designs, reporting the exact empirical coverage $0.938$ from Table 2.",
                "edits": [
                    {
                        "path": "sections/simulation.tex",
                        "section_hint": "Section 5.1",
                        "line_hint": 14,
                        "anchor": {
                            "before": "\\section{Empirical Calibration Study}\n",
                            "target": "It is worth noting that our Dual-Stage Calibration Paradigm universally outperforms baselines and achieves nominal 0.950 coverage across heavy-tailed settings.",
                            "after": "\n",
                        },
                        "replacement": "Under the variance-matched Student-$t_4$ design in Table~2 (Setting~2, $n=200$), the plug-in estimator $\\hat{\\theta}_n$ achieves empirical coverage $0.938$ compared with $0.891$ for unpenalized least squares.",
                    }
                ],
            },
            {
                "id": "P-002",
                "revision": 1,
                "category": "math_proofs",
                "severity": "minor",
                "kind": "edit",
                "title": "Add verified 3-step proof roadmap before Lemma B.2 invocation",
                "addresses": ["R1-2"],
                "rule_ids": ["AW501"],
                "why": "Opening Theorem 1's proof with an explicit bias-variance-projection roadmap lets readers verify how Assumption 2 controls the metric entropy integral.",
                "evidence_basis": "Appendix A, lines 42-88 (existing 3-term triangle inequality decomposition)",
                "consequences": ["Zero changes to theorem statement or rates."],
                "risk": {"touches_math": True, "touches_numbers": False, "touches_protected": False},
                "reply_draft": "We added a three-stage roadmap at the beginning of the proof of Theorem 1 clarifying where Assumption 2 enters the entropy bound.",
                "edits": [
                    {
                        "path": "sections/appendix_proofs.tex",
                        "section_hint": "Appendix A",
                        "line_hint": 42,
                        "anchor": {
                            "before": "\\begin{proof}[Proof of Theorem 1]\n",
                            "target": "Let $\\epsilon > 0$. By Cauchy--Schwarz,",
                            "after": "\n",
                        },
                        "replacement": "We divide the proof into three steps: (i) decomposing $\\|\\hat{\\theta}_n - \\theta^*\\|_2$ into projection bias and empirical-process fluctuation, (ii) bounding the modulus of continuity via Assumption~2, and (iii) balancing the regularization threshold $\\lambda_n \\asymp n^{-2m/(2m+d)}$. Fix $\\epsilon > 0$. By Cauchy--Schwarz,",
                    }
                ],
            },
            {
                "id": "P-003",
                "revision": 1,
                "category": "prose",
                "severity": "polish",
                "kind": "edit",
                "title": "Remove throat-clearing meta-narration in Section 3 intro",
                "addresses": [],
                "rule_ids": ["AW303"],
                "why": "Lead directly with the estimator definition rather than narrating section mechanics.",
                "evidence_basis": "Editorial concision (0 math, citation, or numeric changes)",
                "consequences": ["Safe for one-click Low-Risk Prose Polish approval."],
                "risk": {"touches_math": False, "touches_numbers": False, "touches_protected": False},
                "edits": [
                    {
                        "path": "sections/method.tex",
                        "section_hint": "Section 3",
                        "line_hint": 4,
                        "anchor": {
                            "before": "",
                            "target": "In this section, we will introduce and discuss the penalized discrepancy objective.",
                            "after": "",
                        },
                        "replacement": "The penalized discrepancy estimator minimizes the reproducing-kernel norm of the residual surface.",
                    }
                ],
            },
        ],
    }

    html, _ = build_html_string(demo_review, project_root=None)
    errs = validate_workbench_html(html)
    if errs:
        raise RuntimeError(f"Demo HTML failed validation: {errs}")
    out_fp = REPO_ROOT / "docs" / "demo" / "review.html"
    out_fp.parent.mkdir(parents=True, exist_ok=True)
    out_fp.write_text(html, encoding="utf-8")
    return out_fp


if __name__ == "__main__":
    p = build_synthetic_demo()
    print(f"Built verified synthetic demo: {p}")
