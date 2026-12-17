"""Regression tests for Evidence-Lock comparison (--compare) and CLI exit codes."""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys

import pytest

from aw_lint.evidence import compare_documents
from aw_lint.lexer import lex_tex

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
CLI_SCRIPT = REPO_ROOT / "skills" / "academic-writing" / "scripts" / "audit_manuscript.py"


@pytest.mark.parametrize(
    ("before_body", "after_body"),
    [
        (r"Rate is $n^{-1}$.", r"Rate is $n^{1}$."),
        (r"Bound is $O(n^{-1/2})$.", r"Bound is $O(n^{-1/3})$."),
        ("Coverage was 0.95.", "Coverage was 0.59."),
        (r"Coverage was 95\%.", r"Coverage was 59\%."),
        (r"See \eqref{eq:x}.\label{eq:x}", r"See \eqref{eq:y}.\label{eq:x}"),
        (r"Prior work \cite{a} and \cite{a}.", r"Prior work \cite{a}."),
        (r"\begin{equation}\label{x}a=b\end{equation}", r"\begin{equation}\label{x}\label{x}a=b\end{equation}"),
        (
            "% aw:protect-begin\nCoauthor sentence on pivotal quantity.\n% aw:protect-end",
            "% aw:protect-begin\nEdited coauthor sentence on pivotal quantity.\n% aw:protect-end",
        ),
    ],
)
def test_evidence_mutations_are_detected(before_body: str, after_body: str):
    b_doc = lex_tex(f"\\begin{{document}}\n{before_body}\n\\end{{document}}")
    a_doc = lex_tex(f"\\begin{{document}}\n{after_body}\n\\end{{document}}")
    comp = compare_documents([b_doc], [a_doc])
    assert comp.has_integrity_changes


def test_pure_prose_cleanup_passes_evidence_lock():
    before = r"""
    \begin{document}
    It is worth noting that the plug-in estimator $\hat{\theta}_n$ achieves 0.95 coverage \cite{wahba1990} in \eqref{eq:main}.
    \begin{equation}\label{eq:main}
    \|\hat{\theta}_n - \theta^*\| = O_{\mathbb{P}}(n^{-1/2}).
    \end{equation}
    \end{document}
    """
    after = r"""
    \begin{document}
    The plug-in estimator $\hat{\theta}_n$ achieves 0.95 coverage \cite{wahba1990} in \eqref{eq:main}.
    \begin{equation}\label{eq:main}
    \|\hat{\theta}_n - \theta^*\| = O_{\mathbb{P}}(n^{-1/2}).
    \end{equation}
    \end{document}
    """
    comp = compare_documents([lex_tex(before)], [lex_tex(after)])
    assert not comp.has_integrity_changes


def test_cli_json_and_strict_exit_codes(tmp_path: pathlib.Path):
    b_file = tmp_path / "before.tex"
    a_file = tmp_path / "after.tex"
    b_file.write_text("\\begin{document}\nRate $n^{-1/2}$ with \\cite{a}.\n\\end{document}", encoding="utf-8")
    a_file.write_text("\\begin{document}\nRate $n^{-1/3}$ with \\cite{a}.\n\\end{document}", encoding="utf-8")

    res = subprocess.run(
        [sys.executable, str(CLI_SCRIPT), "--compare", str(b_file), str(a_file), "--strict", "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert res.returncode == 1
    payload = json.loads(res.stdout)
    assert payload["evidence_changed"] is True
    assert any(d["inventory"] == "math_expressions" for d in payload["inventory_diffs"])
