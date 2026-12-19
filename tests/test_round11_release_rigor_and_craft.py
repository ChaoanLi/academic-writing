"""Round 11 adversarial tests for per-library RNG/hyperparam code-release checks, empirical design rigor, AW815-817, and aw.review/2 HTML CLI."""
from __future__ import annotations

import importlib.util
import json
import pathlib
import subprocess
import sys

from aw_lint.lexer import lex_tex
from aw_lint.profiles import get_profile
from aw_lint.rules import analyze_documents

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]


def _load_script_module(name: str, rel_path: str):
    p = REPO_ROOT / rel_path
    spec = importlib.util.spec_from_file_location(name, str(p))
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_code_release_per_library_rng_hyperparams_and_ai_toy_tells(tmp_path: pathlib.Path) -> None:
    rel_mod = _load_script_module("release_audit_r11", "skills/code-release/scripts/release_audit.py")
    repo = tmp_path / "toy_repo"
    repo.mkdir()
    (repo / "requirements.txt").write_text("numpy==2.0.0\ntorch==2.4.0\n", encoding="utf-8")
    (repo / "LICENSE").write_text("MIT\n", encoding="utf-8")
    (repo / "CITATION.cff").write_text("cff-version: 1.2.0\n", encoding="utf-8")
    (repo / "README.md").write_text(
        "# Super Model 🚀🔥\n"
        "![Build](https://example.com/USERNAME/REPO/badge.svg)\n"
        "Reproduces Figure 1 and Table 1 in 12 minutes on 1 GPU.\n",
        encoding="utf-8",
    )
    # Seeds PyTorch ONLY while leaving NumPy unseeded + silent synthetic fallback + filler comments + hyperparam drift!
    (repo / "train.py").write_text(
        "# import necessary libraries\n"
        "import numpy as np\n"
        "# import required modules\n"
        "import torch\n"
        "# initialize variable\n"
        "lr = 3e-4\n"
        "# set variable\n"
        "batch_size = 64\n"
        "torch.manual_seed(42)\n"
        "try:\n"
        "    x = open('real.csv').read()\n"
        "except Exception:\n"
        "    x = np.random.randn(10, 4)\n"
        "try:\n"
        "    y = 1\n"
        "except Exception:\n"
        "    pass\n"
        "# return the result\n"
        "z = np.random.uniform(0, 1)\n",
        encoding="utf-8",
    )
    (repo / "train_v2_final_fixed.py").write_text("x = 1\n", encoding="utf-8")

    paper = tmp_path / "paper.tex"
    paper.write_text(
        r"\section{Experiments} We train with learning rate = 1e-3 and batch size = 128.\begin{figure}\end{figure}\begin{table}\end{table}",
        encoding="utf-8",
    )
    issues = rel_mod.audit_repository(repo, profile="neurips", paper_tex=paper)
    rule_ids = {i.rule_id for i in issues}
    assert "CR104" in rule_ids  # Caught unseeded `numpy` even though `torch.manual_seed(42)` was called!
    assert "CR108" in rule_ids  # Caught `learning_rate` (1e-3 vs 3e-4) and `batch_size` (128 vs 64) drift!
    assert "CR109" in rule_ids  # Caught synthetic fallback inside `except` & `except: pass`!
    assert "CR110" in rule_ids  # Caught `train_v2_final_fixed.py`!
    assert "CR111" in rule_ids  # Caught high-density trivial restatement comments!
    assert "CR205" in rule_ids  # Caught emoji spam & placeholder badge!


def test_empirical_design_checklist_did_iv_rdd_rct_observational(tmp_path: pathlib.Path) -> None:
    nt_mod = _load_script_module("number_trace_r11", "skills/paper-rigor/scripts/number_trace.py")

    obs_overclaim = "Using cross-sectional survey data where we did not randomize, our regression proves that remote work causes higher productivity."
    rep_obs = nt_mod.audit_empirical_design(obs_overclaim, design="auto")
    assert rep_obs["detected_or_requested_design"] == "observational"
    assert rep_obs["passed"] is False and rep_obs["causal_overclaim_on_observational"] is True

    # Negated causal disclaimer in an observational study MUST PASS (never penalize honest restraint!)
    obs_honest = "Using observational cohort data, this study cannot establish the causal effect of remote work."
    assert nt_mod.audit_empirical_design(obs_honest, design="auto")["passed"] is True

    did_incomplete = "We estimate a difference-in-differences specification across 50 states."
    rep_did_bad = nt_mod.audit_empirical_design(did_incomplete, design="did")
    assert rep_did_bad["passed"] is False and "parallel_trends_or_pretrend" in rep_did_bad["missing_identification_obligations"]

    did_clean = "We estimate a difference-in-differences event-study checking pre-trends with state-clustered standard errors."
    assert nt_mod.audit_empirical_design(did_clean, design="did")["passed"] is True

    tex_fp = tmp_path / "did.tex"
    tex_fp.write_text(did_incomplete, encoding="utf-8")
    proc = subprocess.run(
        [sys.executable, str(REPO_ROOT / "skills/paper-rigor/scripts/number_trace.py"), str(tex_fp), "--design", "did", "--strict", "--json"],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 1
    assert json.loads(proc.stdout)["empirical_design_audit"]["passed"] is False


def test_aw815_aw816_aw817_craft_rules() -> None:
    tex = r"""
    \documentclass{article}
    \begin{document}
    \section{Introduction}
    Using an observational cohort survey, our analysis proves that token caching causes lower latency.
    Our contributions are:
    \begin{itemize}
      \item We propose an adaptive cache (\Cref{sec:method}).
      \item Finally, we conduct extensive experiments across benchmarks to demonstrate effectiveness.
    \end{itemize}
    \section{Method}\label{sec:method}
    Details here.
    \section{Related Work}
    \citet{a2021} proposed a static cache for transformers.
    \citet{b2022} introduced a block-sparse eviction policy.
    \citet{c2023} studied quantization of key-value states.
    \citet{d2024} developed token merging under long contexts.
    \end{document}
    """
    p_name, prof = get_profile("ml-conference")
    rep = analyze_documents([lex_tex(tex, "m.tex")], p_name, prof)
    rids = {f["rule_id"] for f in rep["findings"]}
    assert "AW815" in rids
    assert "AW816" in rids
    assert "AW817" in rids


def test_workbench_accepts_aw_review_v2_cli(tmp_path: pathlib.Path) -> None:
    rev_v2 = {
        "schema_version": "aw.review/2",
        "review_id": "rev-v2-test",
        "project_id": "proj-1",
        "archive_id": "snap-001",
        "title": "Workbench v2 CLI Test",
        "mode": "draft_review",
        "crosswalk": {"thm:old": "thm:new"},
        "sources": [{"path": "main.tex"}],
        "comments": [],
        "proposals": [],
    }
    rev_fp = tmp_path / "review_v2.json"
    out_html = tmp_path / "workbench.html"
    rev_fp.write_text(json.dumps(rev_v2), encoding="utf-8")
    proc = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "skills/paper-workbench/scripts/build_review_html.py"),
            str(rev_fp),
            "--out",
            str(out_html),
        ],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr
    assert out_html.is_file() and "Workbench v2 CLI Test" in out_html.read_text(encoding="utf-8")
