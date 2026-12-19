from __future__ import annotations

import json
import pathlib
import subprocess
import sys


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
NUMBER_TRACE = REPO_ROOT / "skills" / "paper-rigor" / "scripts" / "number_trace.py"
RELEASE_AUDIT = REPO_ROOT / "skills" / "code-release" / "scripts" / "release_audit.py"


def test_related_work_rct_does_not_misclassify_observational_study_or_suppress_overclaim(tmp_path: pathlib.Path) -> None:
    tex = r"""
\documentclass{article}
\begin{document}
\section{Introduction}
Unlike prior randomized controlled trials \citep{smith2020}, we analyze regional hospital panel records.
\section{Related Work}
Smith et al. (2020) conducted a randomized controlled trial and field experiment \citep{smith2020}.
Prior studies also used RCT designs to study clinical staffing \citep{jones2021}.
\section{Empirical Analysis}
Using observational data on 2,500 regional clinics, we report associative patterns and control for county fixed effects, though unobserved confounding may remain.
\end{document}
"""
    main_tex = tmp_path / "main.tex"
    main_tex.write_text(tex, encoding="utf-8")
    proc = subprocess.run(
        [sys.executable, str(NUMBER_TRACE), str(main_tex), "--design", "auto", "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    rep = json.loads(proc.stdout)["empirical_design_audit"]
    assert rep["detected_or_requested_design"] == "observational"
    assert rep["passed"] is True
    assert rep["causal_overclaim_on_observational"] is False

    # Now add a genuine causal overclaim in the paper's own empirical section:
    # Related Work's RCT mention must NOT suppress catching the author's own causal overclaim!
    overclaim_tex = tex.replace(
        "we report associative patterns",
        "our regression proves that staffing density causes lower readmissions and causally drives recovery",
    )
    main_tex.write_text(overclaim_tex, encoding="utf-8")
    proc2 = subprocess.run(
        [sys.executable, str(NUMBER_TRACE), str(main_tex), "--design", "auto", "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    rep2 = json.loads(proc2.stdout)["empirical_design_audit"]
    assert rep2["detected_or_requested_design"] == "observational"
    assert rep2["causal_overclaim_on_observational"] is True
    assert rep2["passed"] is False


def test_multifile_follow_inputs_design_audit(tmp_path: pathlib.Path) -> None:
    (tmp_path / "sections").mkdir()
    (tmp_path / "sections" / "related.tex").write_text(
        r"\section{Literature Review} Prior work ran a randomized controlled trial \citep{doe2019}.",
        encoding="utf-8",
    )
    (tmp_path / "sections" / "study.tex").write_text(
        r"\section{Data} We examine an observational cohort of 5,000 hospitals and discuss potential confounding.",
        encoding="utf-8",
    )
    main_tex = tmp_path / "main.tex"
    main_tex.write_text(
        r"\documentclass{article}\begin{document}\input{sections/related}\input{sections/study}\end{document}",
        encoding="utf-8",
    )
    proc = subprocess.run(
        [sys.executable, str(NUMBER_TRACE), str(main_tex), "--design", "auto", "--follow-inputs", "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    rep = json.loads(proc.stdout)["empirical_design_audit"]
    assert rep["detected_or_requested_design"] == "observational"
    assert rep["passed"] is True


def test_release_audit_legacy_skip_root_relative_and_security_preserved(tmp_path: pathlib.Path) -> None:
    # Put repo under an ancestor named `old` to ensure root-relative parts are checked!
    repo = tmp_path / "old" / "jasa_candidate"
    (repo / "src").mkdir(parents=True)
    (repo / "src" / "history").mkdir(parents=True)  # nested `src/history` is real code, NOT top-level legacy!
    (repo / "archive").mkdir(parents=True)

    (repo / "README.md").write_text(
        "# JASA Repro\nRun `python run_all.py` on 4 CPU cores (~12 minutes) to reproduce Figure 1 and Table 1.\n",
        encoding="utf-8",
    )
    (repo / "LICENSE").write_text("MIT License\n", encoding="utf-8")
    (repo / "CITATION.cff").write_text("cff-version: 1.2.0\ntitle: demo\n", encoding="utf-8")
    (repo / "requirements.txt").write_text("numpy==1.26.4\n", encoding="utf-8")
    (repo / "run_all.py").write_text(
        "import numpy as np\nfrom src.history.tracker import step\nif __name__ == '__main__':\n    rng = np.random.default_rng(42)\n    print(step(rng))\n",
        encoding="utf-8",
    )
    (repo / "src" / "history" / "tracker.py").write_text(
        "def step(rng):\n    return float(rng.normal())\n",
        encoding="utf-8",
    )
    # Unreferenced legacy script has a hardcoded cluster path:
    (repo / "archive" / "old_sim_v1_final.py").write_text(
        "DATA = '/scratch/user/researcher/old_run.csv'\n",
        encoding="utf-8",
    )

    proc = subprocess.run(
        [sys.executable, str(RELEASE_AUDIT), str(repo), "--profile", "jasa-acs", "--json", "--strict"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    out = json.loads(proc.stdout)
    assert proc.returncode == 0, out
    assert out["skipped_legacy_dirs"] == ["archive"]
    assert out["skipped_legacy_non_security_issues"] >= 1
    assert out["issues"] == []

    # `--include-legacy` surfaces the historical path & scratch filename issues:
    proc_inc = subprocess.run(
        [sys.executable, str(RELEASE_AUDIT), str(repo), "--profile", "jasa-acs", "--include-legacy", "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    out_inc = json.loads(proc_inc.stdout)
    rule_ids = {iss["rule_id"] for iss in out_inc["issues"]}
    assert "CR101" in rule_ids and "CR110" in rule_ids

    # Security rule CR106 MUST still catch leaked secrets inside `archive/` even when legacy skipping is on!
    fake_secret = "sk-" + "A9b8C7d6E5f4G3h2I1j0K9l8"
    (repo / "archive" / "leaked_token.py").write_text(f"API_KEY = '{fake_secret}'\n", encoding="utf-8")
    proc_sec = subprocess.run(
        [sys.executable, str(RELEASE_AUDIT), str(repo), "--profile", "jasa-acs", "--json", "--strict"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    out_sec = json.loads(proc_sec.stdout)
    assert proc_sec.returncode == 1
    assert any(iss["rule_id"] == "CR106" and "archive/leaked_token.py" in iss["path"] for iss in out_sec["issues"])
