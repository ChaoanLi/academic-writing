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
        (r"Coverage 95\%.", r"Coverage 95."),
        (r"Method A achieves 0.95 and Method B achieves 0.80.", r"Method A achieves 0.80 and Method B achieves 0.95."),
        (r"Let $S = \{x\}$.", r"Let $S = x$."),
        (r"Evaluate $\sin x$.", r"Evaluate $\sinx$."),
        ("\\begin{align}a = 1 \\\\ b = 2\\end{align}", "\\begin{align}b = 2 \\\\ a = 1\\end{align}"),
        (r"\added{weak bound}", r"\added{strong bound}"),
        ("Condition 1 is sufficient.", "Condition 1 is necessary."),
        (
            "\\begin{tabular}{lc} MethodA & 95 \\\\ MethodB & 80 \\end{tabular}",
            "\\begin{tabular}{lc} MethodA & 80 \\\\ MethodB & 95 \\end{tabular}",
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


def test_preamble_macro_body_change_detected():
    b_doc = lex_tex("\\newcommand{\\rate}{n^{-1}}\n\\begin{document}\nBound $\\rate$.\n\\end{document}")
    a_doc = lex_tex("\\newcommand{\\rate}{n^{-2}}\n\\begin{document}\nBound $\\rate$.\n\\end{document}")
    comp = compare_documents([b_doc], [a_doc])
    assert comp.has_integrity_changes
    assert any(d.name == "macro_definitions" and d.changed for d in comp.diffs)


def test_markdown_bracket_display_math_and_currency_guard():
    from aw_lint.lexer import lex_markdown

    b_md = lex_markdown("Computing costs $5 and $10 per run.\n\\[ x = y \\]\n")
    a_md = lex_markdown("Computing costs $5 and $10 per run.\n\\[ x > y \\]\n")
    assert len(b_md.math_counts) == 1
    assert "x=y" in b_md.math_counts
    comp = compare_documents([b_md], [a_md])
    assert comp.has_integrity_changes


def test_layout_sizing_and_numeric_range_do_not_trigger_false_evidence_diff():
    before = r"""
    \begin{document}
    Under Assumptions 1--3, empirical coverage is 0.938 over 500 replications.
    \vspace{-2mm}
    \includegraphics[width=0.4\linewidth]{figs/plot.pdf}
    \end{document}
    """
    after = r"""
    \begin{document}
    Under Assumptions 1 to 3, empirical coverage is 0.938 over 500 replications.
    \vspace{-4mm}
    \includegraphics[width=0.8\linewidth]{figs/plot.pdf}
    \end{document}
    """
    comp = compare_documents([lex_tex(before)], [lex_tex(after)])
    assert not comp.has_integrity_changes


def test_declared_deltas_authorize_approved_number_update():
    b_doc = lex_tex("\\begin{document}\nEmpirical coverage is 0.950.\n\\end{document}")
    a_doc = lex_tex("\\begin{document}\nEmpirical coverage is 0.938.\n\\end{document}")
    assert compare_documents([b_doc], [a_doc]).has_integrity_changes
    comp_auth = compare_documents(
        [b_doc],
        [a_doc],
        declared_deltas={"numeric_literals": {"-": ["0.950"], "+": ["0.938"]}, "allow_numeric_reorder": True},
    )
    assert not comp_auth.has_integrity_changes

