"""Tests for L0-L5 layered craft checks (AW801-AW814), per-theorem quantifier parity, peer dedup, & monotonic ratchet."""
from __future__ import annotations

import json
import pathlib

from aw_lint.evidence import compare_documents
from aw_lint.lexer import lex_tex
from aw_lint.profiles import get_profile
from aw_lint.ratchet import init_ratchet_lock, verify_and_advance_ratchet
from aw_lint.rules import analyze_documents
from aw_lint.tex_fingerprint import build_peer_tex_fingerprint


def test_per_theorem_quantifier_swap_caught_by_evidence_compare() -> None:
    before = (
        r"\begin{document}" "\n"
        r"\begin{theorem}\label{thm:a}For all designs, bound A holds with probability at least 0.95.\end{theorem}" "\n"
        r"\begin{theorem}\label{thm:b}For some designs, bound B holds pointwise.\end{theorem}" "\n"
        r"\end{document}"
    )
    after = (
        r"\begin{document}" "\n"
        r"\begin{theorem}\label{thm:a}For some designs, bound A holds with probability at least 0.95.\end{theorem}" "\n"
        r"\begin{theorem}\label{thm:b}For all designs, bound B holds pointwise.\end{theorem}" "\n"
        r"\end{document}"
    )
    comp = compare_documents([lex_tex(before)], [lex_tex(after)])
    assert comp.has_integrity_changes is True
    scoped_diff = next(d for d in comp.diffs if d.name == "theorem_scoped_bindings")
    assert scoped_diff.changed is True


def test_peer_tex_fingerprint_deduplicates_identical_files_and_marks_k3_uncalibrated(tmp_path: pathlib.Path) -> None:
    body = "Statistical inference under weak dependence achieves valid finite-sample coverage across designs. " * 30
    p1 = tmp_path / "copy1.tex"
    p1.write_text(f"\\documentclass{{article}}\\begin{{document}}\\section{{Introduction}}\n{body}\\end{{document}}", encoding="utf-8")
    # Passing the exact same file 5 times must yield k_effective == 1, NOT 5!
    fp_dup = build_peer_tex_fingerprint([p1, p1, p1, p1, p1], venue="ICML")
    assert fp_dup["k_effective"] == 1

    # 3 distinct files -> k_effective == 3, loo_calibrated MUST be False (`descriptive_uncalibrated`)!
    distinct_paths: list[pathlib.Path] = []
    for idx in range(3):
        px = tmp_path / f"distinct_{idx}.tex"
        px.write_text(
            f"\\documentclass{{article}}\\begin{{document}}\\section{{Introduction}}\nDistinct variant {idx}. {body}\\end{{document}}",
            encoding="utf-8",
        )
        distinct_paths.append(px)
    fp3 = build_peer_tex_fingerprint(distinct_paths, venue="ICML")
    assert fp3["k_effective"] == 3
    assert fp3["features"]["f05_intro_paragraph_headings"]["loo_calibrated"] is False
    assert fp3["features"]["f05_intro_paragraph_headings"]["norm"] == "descriptive_uncalibrated"


def test_aw801_to_aw814_deep_craft_and_negative_controls() -> None:
    flawed_tex = r"""
\documentclass{article}
\usepackage[margin=0.7in]{geometry}
\linespread{0.94}
\begin{document}
\section{Introduction}
Let $\mathcal{Z}_{dead}$ denote an unused opening filtration. We do not claim optimality here.
Naive Bayes~\citep{lewis1998} is classical, whereas prior score aggregation~\citep{smith2024} completely ignores correlation and fails to control false positives.
Code is at https://github.com/realauthor/shrinkage-repo and https://bit.ly/secret123 (see Section ??).

\paragraph{Contributions.}
\begin{itemize}
\item We prove a minimax detection lower bound across adaptive adversaries.
\item We design a fast blockwise rotation estimator for streaming text.
\end{itemize}

\section{Theory}
We do not claim universality beyond sub-Gaussian tails.
\begin{assumption}\label{ass:unused}
Moments above order four are uniformly bounded.
\end{assumption}
\begin{theorem}\label{thm:main}
Under the above conditions, for all $n \ge 10$, error satisfies $R_n \le 0.05$.
\end{theorem}
\begin{proof}
Immediate by Markov inequality.
\end{proof}

\section{Experiments}
\vspace{-4mm}
We do not claim real-time throughput on mobile CPUs. Table~\ref{tab:res} reports $0.91 \pm 0.02$.
\begin{table}[t]
\caption{Overview of our experimental results on benchmark datasets.}
\label{tab:res}
\begin{tabular}{lc}
Method & Score \\
Ours & $0.91 \pm 0.02$ \\
\end{tabular}
\end{table}

\appendix
\section{Deferred Proofs}
\begin{theorem}[Restatement of Theorem~\ref{thm:main}]
For some $n \ge 20$, error satisfies $R_n < 0.10$.
\end{theorem}
\end{document}
"""
    p_name, prof = get_profile("ml-conference")
    rep = analyze_documents([lex_tex(flawed_tex, "flawed.tex")], p_name, prof)
    rules = {f["rule_id"] for f in rep["findings"]}
    # Verify every single L1-L5 detector fired:
    assert "AW801" in rules  # Unanchored contribution bullets
    assert "AW803" in rules  # Disclaimer diffused across 3 non-Discussion sections
    assert "AW804" in rules  # Appendix restatement drifted ('for all n>=10, <=0.05' vs 'for some n>=20, <0.10')
    assert "AW805" in rules  # Unused labeled assumption `ass:unused`
    assert "AW806" in rules  # Zombie symbol `\mathcal{Z}_{dead}`
    assert "AW807" in rules  # Opaque 'Under the above conditions' in Theorem
    assert "AW808" in rules  # Hostile 'completely ignores / fails to' near \citep{smith2024} (while Naive Bayes passed!)
    assert "AW809" in rules  # Label-only caption 'Overview of our experimental results...'
    assert "AW810" in rules  # `\pm` without SE/SD/CI disclosure
    assert "AW812" in rules  # geometry, \linespread, \vspace{-4mm}
    assert "AW813" in rules  # `??` and `bit.ly`
    assert "AW814" in rules  # Non-anonymous `github.com/realauthor/...`

    # Verify Naive Bayes alone produces ZERO AW808 hits!
    nb_tex = r"\begin{document}\section{Related Work}Naive Bayes~\citep{lewis1998} models conditional independence cleanly.\end{document}"
    rep_nb = analyze_documents([lex_tex(nb_tex, "nb.tex")], p_name, prof)
    assert not any(f["rule_id"] == "AW808" for f in rep_nb["findings"])


def test_six_layer_monotonic_ratchet_blocks_cross_layer_regression_and_oscillation(tmp_path: pathlib.Path) -> None:
    lock_fp = tmp_path / ".ratchet.lock.json"
    p_name, prof = get_profile("ml-conference")

    v0 = (
        r"\documentclass{article}" "\n"
        r"\begin{document}" "\n"
        r"\begin{abstract}Estimation risk decreases monotonically with sample size across 1,000 trials.\end{abstract}" "\n"
        r"\section{Introduction}" "\n"
        r"Conformal calibration controls coverage under exchangeability~\citep{smith2024}." "\n\n"
        r"Covariate shift degrades classical quantile intervals in sequential batches." "\n\n"
        r"\paragraph{Contributions.}" "\n"
        r"\begin{itemize}\item We prove finite-sample calibration in Theorem~\ref{thm:1}.\end{itemize}" "\n"
        r"\section{Main Result}" "\n"
        r"\begin{theorem}\label{thm:1}For all $n \ge 50$, type-I error satisfies $\alpha_n \le 0.05$.\end{theorem}" "\n"
        r"\end{document}"
    )
    init_res = init_ratchet_lock([lex_tex(v0, "m.tex")], p_name, prof, lock_fp)
    assert init_res["status"] == "INITIALIZED"

    # Attempt 1 (L4 skim/prose pass that over-steers by chopping Intro into 4 `Why...` headings): BLOCKED by L3 envelope/defect ratchet!
    v_oversteered = v0.replace(
        "Conformal calibration controls coverage",
        "\\paragraph{Why coverage?} Conformal calibration controls coverage",
    ).replace(
        "Covariate shift degrades",
        "\\paragraph{Why shift?}\nText.\n\n\\paragraph{Why degradation?}\nCovariate shift degrades",
    )
    r1 = verify_and_advance_ratchet([lex_tex(v_oversteered, "m.tex")], p_name, prof, lock_fp, target_layer="L4", advance=True)
    assert r1["passed"] is False
    assert r1["defect_regressions"] or r1["envelope_regressions"]

    # Attempt 2 (L5 page-squeeze pass that injects `\vspace{-5mm}` or silently alters `for all` -> `for some`): BLOCKED!
    v_bad_l5 = v0.replace("For all", "For some") + "\n\\vspace{-5mm}\n"
    r2 = verify_and_advance_ratchet([lex_tex(v_bad_l5, "m.tex")], p_name, prof, lock_fp, target_layer="L5", advance=True)
    assert r2["passed"] is False
    assert any("theorem_scoped_bindings" in x for x in r2["invariant_violations"])
    assert any(d["rule_id"] == "AW812" for d in r2["defect_regressions"])

    # Attempt 3 (Clean L4 prose tightening preserving all L0-L3 invariants): PASSES & advances!
    v_clean_l4 = v0.replace("in sequential batches.", "across sequential batches.")
    r3 = verify_and_advance_ratchet([lex_tex(v_clean_l4, "m.tex")], p_name, prof, lock_fp, target_layer="L4", advance=True)
    assert r3["passed"] is True and r3["highest_verified_layer"] == "L4"

    # Attempt 4 (Clean L5 pass): PASSES, then reverting back to v0 triggers `oscillation_detected` (A -> B -> A)!
    v_clean_l5 = v_clean_l4.replace("across sequential batches.", "over sequential batches.")
    assert verify_and_advance_ratchet([lex_tex(v_clean_l5, "m.tex")], p_name, prof, lock_fp, target_layer="L5", advance=True)["passed"] is True
    r_osc = verify_and_advance_ratchet([lex_tex(v0, "m.tex")], p_name, prof, lock_fp, target_layer="L5", advance=False)
    assert r_osc["passed"] is False and r_osc["oscillation_detected"] is True


def test_round10_overhaul_diagnose_crosswalk_ratchet_epochs_and_workbench_v2(tmp_path: pathlib.Path) -> None:
    import hashlib
    import sys
    from aw_lint.overhaul import compute_structural_crosswalk, diagnose_manuscript_overhaul
    from aw_lint.ratchet import init_ratchet_lock, rebaseline_ratchet_epoch, verify_and_advance_ratchet

    wb_dir = pathlib.Path(__file__).resolve().parents[1] / "skills" / "paper-workbench" / "scripts"
    if str(wb_dir) not in sys.path:
        sys.path.insert(0, str(wb_dir))
    from apply_decisions import apply_review_decisions, render_response_letter_tex
    from build_review_html import canonical_review_sha256

    v0_buried = (
        "\\documentclass{article}\n\\title{A Study of Ridge Estimators}\n\\begin{document}\n"
        "\\begin{abstract}We study ridge regression across noisy regression problems.\\end{abstract}\n"
        "\\section{Introduction}\nShrinkage estimation is useful~\\citep{hoerl1970} with 92.4\\% coverage.\n"
        "\\section{Preliminaries}\n" + ("Long background definitions before our method appears. " * 45) + "\n"
        "\\section{Related Work}\n" + ("Extended chronological survey before core theorem. " * 45) + "\n"
        "\\section{Core Estimator}\\label{sec:core}\n"
        "\\begin{theorem}\\label{thm:main}For all $n \\ge 20$, coverage reaches 92.4\\%~\\citep{hoerl1970}.\\end{theorem}\n"
        "\\section{Experiments}\nWe leave empirical comparison to future work.\n"
        "\\end{document}\n"
    )
    diag = diagnose_manuscript_overhaul(v0_buried)
    codes = {f["code"] for f in diag["findings"]}
    assert "PACKAGING_WEAK_TITLE" in codes
    assert "PACKAGING_NO_QUANT_ANCHOR" in codes
    assert "BURIED_PUNCHLINE" in codes
    assert "BLOATED_PRELIMINARIES" in codes
    assert "EXPERIMENT_REDO_NEEDED" in codes
    assert diag["recommend_phase1_overhaul"] is True

    v1_reorg = (
        "\\documentclass{article}\n\\title{Cross-Validated James-Stein Shrinkage: Minimax Risk Under Heavy Tails}\n"
        "\\begin{document}\n"
        "\\begin{abstract}Cross-validated shrinkage achieves 95.8\\% coverage with 4.2x lower mean-squared error.\\end{abstract}\n"
        "\\section{Introduction}\nSee Section~\\ref{sec:core} and Theorem~\\ref{thm:main}~\\citep{hoerl1970}.\n"
        "\\section{Core Estimator}\\label{sec:core}\n"
        "\\begin{theorem}\\label{thm:main}For all $n \\ge 20$, coverage reaches 95.8\\%.\\end{theorem}\n"
        "\\section{Experiments}\nMulti-seed evaluation achieves 95.8\\% coverage.\n"
        "\\section{Related Work}\nConcise positioning.\n"
        "\\end{document}\n"
    )
    cw = compute_structural_crosswalk(v0_buried, v1_reorg)
    assert cw["valid"] is True
    assert "formerly Section 4" in cw["label_crosswalk"]["sec:core"]["response_letter_locator"]

    # Subtraction-safe L1 ratchet + epoch rebaseline/restore without oscillation penalty
    p_name, prof = get_profile("ml-conference")
    lock_p = tmp_path / "r10.lock.json"
    init_ratchet_lock([lex_tex(v0_buried, "m.tex")], p_name, prof, lock_p)
    # Cutting duplicate repetition of `\citep{hoerl1970}` in Theorem while keeping Intro citation passes L2!
    v0_cut_dup = v0_buried.replace("92.4\\%~\\citep{hoerl1970}.", "92.4\\%.")
    assert verify_and_advance_ratchet([lex_tex(v0_cut_dup, "m.tex")], p_name, prof, lock_p, target_layer="L2", advance=True)["passed"] is True
    # Explicit archive restore starts Epoch 2 without oscillation failure!
    reb = rebaseline_ratchet_epoch([lex_tex(v0_buried, "m.tex")], p_name, prof, lock_p, archive_id="snap-v0", operation="restore_archive")
    assert reb["epoch"] == 2
    assert verify_and_advance_ratchet([lex_tex(v0_buried, "m.tex")], p_name, prof, lock_p, target_layer="L1", advance=True)["passed"] is True

    # aw.review/2 packaging_alternatives + selected_alternative + dry-run preview banner response letter + crosswalk locator
    ms_fp = tmp_path / "main.tex"
    ms_fp.write_text(v0_buried, encoding="utf-8")
    ms_sha = hashlib.sha256(ms_fp.read_bytes()).hexdigest()
    rev_v2 = {
        "schema_version": "aw.review/2",
        "review_id": "ov-rev-2",
        "archive_id": "snap-v0",
        "mode": "revise_and_resubmit",
        "crosswalk": cw,
        "sources": [{"path": "main.tex", "sha256": ms_sha}],
        "comments": [{"id": "R1-1", "reviewer": "Reviewer 1", "verbatim": "Title is too vague and move Core Estimator earlier."}],
        "proposals": [
            {
                "id": "P-TITLE",
                "category": "structure",
                "severity": "major",
                "kind": "packaging_alternatives",
                "title": "Replace generic title with specific mechanism title",
                "target_label": "sec:core",
                "addresses": ["R1-1"],
                "why": "Front-load mechanism and scaling payoff.",
                "alternatives": [
                    {"id": "opt_a", "label": "Option A", "replacement": "\\title{Adaptive Ridge Shrinkage for High-Dimensional Regression}"},
                    {"id": "opt_b", "label": "Option B", "replacement": "\\title{Cross-Validated James-Stein Shrinkage: Minimax Risk}"},
                ],
                "edits": [
                    {
                        "path": "main.tex",
                        "anchor": {"before": "\\documentclass{article}\n", "target": "\\title{A Study of Ridge Estimators}", "after": "\n\\begin{document}"},
                        "replacement": "\\title{Adaptive Ridge Shrinkage for High-Dimensional Regression}",
                    }
                ],
            }
        ],
    }
    rsha = canonical_review_sha256(rev_v2)
    dec_v2 = {
        "schema_version": "aw.decisions/1",
        "review_id": "ov-rev-2",
        "review_sha256": rsha,
        "decisions": [{"proposal_id": "P-TITLE", "proposal_revision": 1, "verdict": "accept", "selected_alternative": "opt_b", "note": "Picked B"}],
    }
    dry_rec, _ = apply_review_decisions(rev_v2, dec_v2, project_root=tmp_path, apply_to_disk=False)
    dry_letter = render_response_letter_tex(
        rev_v2,
        {"P-TITLE": dec_v2["decisions"][0]},
        set(dry_rec["accepted_proposals"]),
        is_applied=False,
    )
    assert "DRAFT PREVIEW" in dry_letter and "formerly Section 4" in dry_letter

    app_rec, _ = apply_review_decisions(rev_v2, dec_v2, project_root=tmp_path, apply_to_disk=True)
    assert app_rec["status"] == "applied"
    assert "Cross-Validated James-Stein Shrinkage: Minimax Risk" in ms_fp.read_text(encoding="utf-8")
    final_letter = render_response_letter_tex(
        rev_v2,
        {"P-TITLE": dec_v2["decisions"][0]},
        set(app_rec["accepted_proposals"]),
        is_applied=True,
    )
    assert "DRAFT PREVIEW" not in final_letter and "formerly Section 4" in final_letter
