"""Tests for 23-feature section-aware peer `.tex` fingerprinting, small-K calibration, & anti-over-steering rules."""
from __future__ import annotations

import gzip
import json
import pathlib
import subprocess
import sys

from aw_lint.lexer import lex_tex
from aw_lint.profiles import get_profile
from aw_lint.rules import analyze_documents
from aw_lint.tex_fingerprint import (
    build_peer_tex_fingerprint,
    compare_candidate_to_peer_fingerprint,
    extract_tex_structural_features,
)

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
AUDIT_CLI = REPO_ROOT / "skills" / "academic-writing" / "scripts" / "audit_manuscript.py"


def _make_clean_icml_peer_tex(idx: int, intro_questions: int = 0, intro_paras_headings: int = 0) -> str:
    filler = (
        "Variance-reduced stochastic gradient methods accelerate empirical risk minimization under strong convexity "
        "with a controlled gradient evaluation budget. Classical mini-batch estimators stall near the optimum when gradient noise "
        "persists across epochs or under heavy-tailed covariates. Our analysis characterizes the convergence boundary "
        "and establishes finite-sample excess-risk bounds across realistic optimization regimes. "
    )
    q_line = "Can an optimizer preserve linear convergence under heavy-tailed gradient noise?" if intro_questions > 0 else "Linear convergence under heavy-tailed noise remains open."
    p_head = "\\paragraph{Noise setting.} Heavy-tailed batches perturb gradient norms.\n\n" if intro_paras_headings > 0 else ""
    return rf"""
\documentclass{{article}}
\newtheorem{{theorem}}{{Theorem}}
\begin{{document}}
\title{{Peer Optimization Paper {idx}}}
\begin{{abstract}}
Variance-reduced gradient estimators accelerate empirical risk minimization with a fixed oracle budget of 50 passes.
We show that iteration complexity scales linearly with condition number at a logarithmic memory overhead, halving validation loss across 1,000,000 training examples without step-size tuning.
\end{{abstract}}

\section{{Introduction}}
{filler}

{q_line} {filler}

{p_head}{filler}

\paragraph{{Contributions.}}
\begin{{itemize}}
\item We characterize the finite-sample convergence rate under heavy-tailed gradient noise.
\item We construct an adaptive control-variate step controlling excess risk uniformly.
\item We benchmark across five UCI classification datasets and three convex losses.
\end{{itemize}}

\section{{Statistical Formulation and Main Guarantees}}
{filler}
\begin{{theorem}}[Minimax Excess-Risk Boundary]
For any first-order method at confidence $1 - \alpha$, oracle complexity satisfies $n \ge c \log(1/\alpha)/\mu^2$.
\end{{theorem}}

\section{{Experiments}}
\paragraph{{Datasets and models.}} {filler}
\paragraph{{Baselines.}} {filler}

\section{{Related Work}}
\paragraph{{Control-variate methods.}} {filler}
\paragraph{{Heavy-tailed optimization.}} {filler}

\section{{Conclusion}}
{filler}
\end{{document}}
"""


def _make_oversteered_ml_draft_tex(use_pseudo_bold_displacement: bool = False) -> str:
    h_cmd = (
        lambda title: rf"\noindent\textbf{{{title}}} "
        if use_pseudo_bold_displacement
        else rf"\paragraph{{{title}}} "
    )
    filler = (
        "Stochastic optimization requires bounding inner-product variance between mini-batch gradients and control snapshots "
        "under bounded fourth moments. Existing analyses assume sub-Gaussian gradient noise. "
    )
    return rf"""
\documentclass{{article}}
\newtheorem{{theorem}}{{Theorem}}
\begin{{document}}
\title{{Over-Steered Optimization Draft}}
\begin{{abstract}}
We prove that the convergence rate obeys $\sqrt{{2}}\,z_\alpha/\mu$ under strong convexity $\mu > 0$ at significance $\alpha=0.01$, reducing oracle calls from $\Theta(\log k)$ to $\Omega(k)$ across batch factor $k$.
\end{{abstract}}

\section{{Introduction}}
{h_cmd("Why gradient variance accumulates?")}
Training loops reuse stale snapshots across epochs. How quickly does staleness degrade convergence?

{h_cmd("Why heavy tails break step sizes.")}
We address two core questions: (Q1) When does classical SGD diverge under heavy tails? (Q2) Can clipped snapshots restore $\Omega(k)$ acceleration?

{h_cmd("Why existing optimizers fall short.")}
{filler} This provides \textbf{{unprecedented convergence speed}}, \textbf{{seamless deployment}}, and \textbf{{zero memory overhead}} in production.

{h_cmd("Why snapshot schedules matter.")}
{filler}

{h_cmd("Why our analysis is tight.")}
{filler}

\paragraph{{Contributions.}}
\begin{{itemize}}
\item First contribution item here.
\item Second contribution item here.
\end{{itemize}}

\section{{Theory}}
{filler}
\begin{{theorem}}[Groundbreaking Unified Master Bound]
Under Assumption 1, risk is bounded by $\alpha$.
\end{{theorem}}

\section{{Experiments}}
\paragraph{{Datasets.}} {filler}
\end{{document}}
"""


def test_5_peer_icml_calibration_and_anti_displacement(tmp_path: pathlib.Path) -> None:
    peers_dir = tmp_path / "reviews" / "peers" / "tex_src"
    peers_dir.mkdir(parents=True)

    peer_paths: list[pathlib.Path] = []
    for idx in range(5):
        q_cnt = 0 if idx < 3 else 1
        p_cnt = 0 if idx < 3 else 1
        tex_str = _make_clean_icml_peer_tex(idx + 1, intro_questions=q_cnt, intro_paras_headings=p_cnt)
        if idx == 0:
            gz_p = peers_dir / "peer1_svrg.gz"
            gz_p.write_bytes(gzip.compress(tex_str.encode("utf-8")))
            peer_paths.append(gz_p)
        else:
            p_dir = peers_dir / f"peer{idx + 1}"
            p_dir.mkdir()
            (p_dir / "main.tex").write_text(tex_str, encoding="utf-8")
            peer_paths.append(p_dir)

    fp = build_peer_tex_fingerprint(peer_paths, venue="ICML", year_window=(2024, 2026))
    assert fp["k_effective"] == 5
    assert fp["features"]["f01_abs_inline_math"]["values"] == [0.0, 0.0, 0.0, 0.0, 0.0]
    assert fp["features"]["f01_abs_inline_math"]["n_zero"] == 5
    assert fp["features"]["f05_intro_paragraph_headings"]["n_zero"] == 3
    assert fp["features"]["f09_intro_question_marks"]["n_zero"] == 3

    for idx in range(5):
        clean_peer_tex = _make_clean_icml_peer_tex(idx + 1, intro_questions=(0 if idx < 3 else 1), intro_paras_headings=(0 if idx < 3 else 1))
        peer_cmp = compare_candidate_to_peer_fingerprint(clean_peer_tex, fp)
        assert peer_cmp["directives"] == []

    bad_draft = _make_oversteered_ml_draft_tex(use_pseudo_bold_displacement=False)
    cmp_bad = compare_candidate_to_peer_fingerprint(bad_draft, fp)
    groups = {d["group"] for d in cmp_bad["directives"]}
    assert "abstract_math" in groups
    assert "intro_fragmentation" in groups
    assert "intro_questions" in groups
    assert len(cmp_bad["profile_overrides"]) >= 1
    for d in cmp_bad["directives"]:
        assert "f01_" not in d["directive_en"] and "f05_" not in d["directive_en"]

    sneaky_draft = _make_oversteered_ml_draft_tex(use_pseudo_bold_displacement=True)
    cmp_sneaky = compare_candidate_to_peer_fingerprint(sneaky_draft, fp, before_source=bad_draft)
    assert cmp_sneaky["displacement_check"]["displacement_detected"] is True
    assert "intro_fragmentation" in {d["group"] for d in cmp_sneaky["directives"]}

    # End-to-end CLI check via `audit_manuscript.py --peer-tex-dir`
    draft_fp = tmp_path / "draft.tex"
    draft_fp.write_text(bad_draft, encoding="utf-8")
    saved_pf = tmp_path / "saved_fp.json"
    proc = subprocess.run(
        [
            sys.executable,
            str(AUDIT_CLI),
            str(draft_fp),
            "--profile",
            "ml-conference",
            "--peer-tex-dir",
            str(peers_dir),
            "--venue",
            "ICML",
            "--save-peer-fingerprint",
            str(saved_pf),
            "--json",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert proc.returncode == 0
    assert saved_pf.is_file()
    cli_rep = json.loads(proc.stdout)
    rule_ids = {f["rule_id"] for f in cli_rep["findings"]}
    assert {"AW701", "AW702", "AW703", "AW704", "AW705", "AW710"}.issubset(rule_ids)


def test_negative_controls_statistical_idioms_and_experiments_locators() -> None:
    # Zhang & Shao style `$t$-statistic` once in Abstract, `Example 1:` colon heading, table header `\textbf`,
    # and `\paragraph{Datasets.}` in Experiments under `ml-conference` must NOT trigger AW701..AW705!
    clean_tex = r"""
\documentclass{article}
\newtheorem{theorem}{Theorem}
\begin{document}
\begin{abstract}
We study a self-normalized $t$-statistic for weakly dependent time series and show that nominal 95\% coverage holds in finite samples.
\end{abstract}
\section{Introduction}
 Inference for dependent data requires estimating long-run variance. Classical plug-in bandwidths suffer from size distortion when autocorrelation is strong.

Our studentized pivot avoids bandwidth tuning while preserving asymptotic power across local alternatives.

\section{Main Results}
\subsection{Example 1: Autoregressive Gaussian Design}
\begin{theorem}[Sharp Minimax Adaptive Rate]
Under Conditions (A) and (B), the estimator achieves minimax risk.
\end{theorem}

\section{Experiments}
\paragraph{Datasets.} We test three autoregressive designs across 1,000 replications.
\paragraph{Baselines.} We compare against Andrews plug-in kernel estimators in Table~\ref{tab:main}.
\begin{table}[t]
\caption{Empirical size and power across sample sizes and correlation parameters.}
\label{tab:main}
\begin{tabular}{lcc}
\textbf{Method} & \textbf{Size} & \textbf{Power} \\
Ours & 0.051 & 0.892 \\
\end{tabular}
\end{table}
\end{document}
"""
    feats = extract_tex_structural_features(clean_tex)["features"]
    assert feats["f01_abs_inline_math"] == 1
    assert feats["f02_abs_complex_math"] == 0
    assert feats["f13_body_mid_sentence_bold"] == 0
    assert feats["f20_theory_promotional_thm_titles"] == 0
    assert feats["f22_headings_colon_or_question_non_exp"] == 0

    doc = lex_tex(clean_tex, "clean.tex")
    p_name, prof = get_profile("ml-conference")
    rep = analyze_documents([doc], p_name, prof)
    aw7_hits = [f for f in rep["findings"] if f["rule_id"].startswith("AW7")]
    assert aw7_hits == []
