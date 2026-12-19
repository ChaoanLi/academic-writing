"""Integration tests for paper-workbench, paper-rigor, and code-release skills."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import subprocess
import sys
import zipfile

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]


def _load_script(skill: str, script_name: str):
    p = REPO_ROOT / "skills" / skill / "scripts" / script_name
    spec = importlib.util.spec_from_file_location(f"{skill.replace('-', '_')}_{p.stem}", p)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_workbench_html_xss_hardening_and_apply_roundtrip(tmp_path: pathlib.Path):
    wb_html = _load_script("paper-workbench", "build_review_html.py")
    wb_val = _load_script("paper-workbench", "validate_html.py")
    wb_apply = _load_script("paper-workbench", "apply_decisions.py")

    sec_dir = tmp_path / "sections"
    sec_dir.mkdir()
    sim_tex = sec_dir / "sim.tex"
    orig_tex = (
        "\\begin{document}\n"
        "It is worth noting that empirical coverage is 0.950 under Setting 2.\n"
        "\\end{document}\n"
    )
    sim_tex.write_text(orig_tex, encoding="utf-8")
    abs_tex = sec_dir / "abstract.tex"
    abs_tex.write_text("Abstract mentions 0.950 coverage as well.\n", encoding="utf-8")

    sha_sim = hashlib.sha256(sim_tex.read_bytes()).hexdigest()
    review_obj = {
        "schema_version": "aw.review/1",
        "review_id": "test-run-01",
        "mode": "revise_and_resubmit",
        "sources": [{"path": "sections/sim.tex", "sha256": sha_sim, "eol": "lf"}],
        "comments": [
            {
                "id": "R1-1",
                "reviewer": "Reviewer 1",
                "verbatim": "Malicious payload </script><script>alert(1)</script> & coverage check.",
                "severity": "major",
            }
        ],
        "proposals": [
            {
                "id": "P-01",
                "revision": 1,
                "category": "evidence_claims",
                "severity": "major",
                "kind": "edit",
                "title": "Align coverage with CSV (0.938)",
                "addresses": ["R1-1"],
                "why": "Match Table 2 row 4.",
                "declared_deltas": {"numeric_literals": {"-": ["0.950"], "+": ["0.938"]}, "allow_numeric_reorder": True},
                "reply_draft": "Updated Section 5 coverage to 0.938.",
                "edits": [
                    {
                        "path": "sections/sim.tex",
                        "anchor": {
                            "before": "\\begin{document}\n",
                            "target": "It is worth noting that empirical coverage is 0.950 under Setting 2.",
                            "after": "\n\\end{document}",
                        },
                        "replacement": "Under Setting 2, empirical coverage is 0.938.",
                    }
                ],
            }
        ],
    }

    html_str, rev_sha = wb_html.build_html_string(review_obj, project_root=tmp_path)
    assert "</script><script>" not in html_str
    assert wb_val.validate_workbench_html(html_str, expected_review_obj=review_obj) == []
    # Tampered review_obj must fail provenance validation
    tampered_review = json.loads(json.dumps(review_obj))
    tampered_review["title"] = "Tampered"
    assert any("does not match" in e for e in wb_val.validate_workbench_html(html_str, expected_review_obj=tampered_review))
    # Auto-scanned repeat-number warning from abstract.tex should appear in enriched payload!
    assert "abstract.tex:1" in html_str

    # 1. Stale review_sha256 must be rejected
    bad_decisions = {
        "schema_version": "aw.decisions/1",
        "review_id": "test-run-01",
        "review_sha256": "0" * 64,
        "decisions": [{"proposal_id": "P-01", "proposal_revision": 1, "verdict": "accept"}],
    }
    with pytest.raises(ValueError, match="STALE_DECISIONS"):
        wb_apply.apply_review_decisions(review_obj, bad_decisions, tmp_path, apply_to_disk=True)

    # 2. Undeclared evidence delta must be blocked BEFORE touching disk
    review_undeclared = json.loads(json.dumps(review_obj))
    del review_undeclared["proposals"][0]["declared_deltas"]
    undec_sha = wb_html.canonical_review_sha256(review_undeclared)
    undec_decisions = {
        "schema_version": "aw.decisions/1",
        "review_id": "test-run-01",
        "review_sha256": undec_sha,
        "decisions": [{"proposal_id": "P-01", "proposal_revision": 1, "verdict": "accept"}],
    }
    with pytest.raises(ValueError, match="UNDECLARED_EVIDENCE_CHANGE"):
        wb_apply.apply_review_decisions(review_undeclared, undec_decisions, tmp_path, apply_to_disk=True)
    assert sim_tex.read_text(encoding="utf-8") == orig_tex

    # 3. Valid declared decision applies cleanly and generates response letter
    good_decisions = {
        "schema_version": "aw.decisions/1",
        "review_id": "test-run-01",
        "review_sha256": rev_sha,
        "decisions": [{"proposal_id": "P-01", "proposal_revision": 1, "verdict": "accept", "note": "Verified CSV"}],
    }
    receipt, _ = wb_apply.apply_review_decisions(review_obj, good_decisions, tmp_path, apply_to_disk=True)
    assert receipt["status"] == "applied"
    assert "0.938" in sim_tex.read_text(encoding="utf-8")
    letter = wb_apply.render_response_letter_tex(
        review_obj,
        {"P-01": good_decisions["decisions"][0]},
        {"P-01"},
    )
    assert "R1-1" in letter and "0.938" in letter

    # 4. LaTeX injection in untrusted reviewer verbatim/note must be escaped
    inj_review = json.loads(json.dumps(review_obj))
    inj_review["comments"][0]["verbatim"] = "Check 95% CI \\input{/etc/passwd} & $x_1$"
    inj_letter = wb_apply.render_response_letter_tex(
        inj_review,
        {"P-01": {"verdict": "reject", "note": "Declined % hidden comment \\end{document}"}},
        set(),
    )
    assert "\\%" in inj_letter
    assert "\\textbackslash{}input" in inj_letter
    assert "\\textbackslash{}end\\{document\\}" in inj_letter


def test_number_trace_sign_specificity_and_selector_manifest(tmp_path: pathlib.Path):
    nt = _load_script("paper-rigor", "number_trace.py")

    res_csv = tmp_path / "cov.csv"
    res_csv.write_text("method,n,val\nPK,200,0.9384\nOLS,200,0.2500\n", encoding="utf-8")

    # Sign mismatch (-0.2500), default complement (0.7500), and commented numbers (% 0.938) must be handled strictly!
    tex_fp = tmp_path / "main.tex"
    tex_fp.write_text(
        "\\begin{document}\n"
        "% 0.250 commented out should be ignored\n"
        "PK achieves 93.84\\%, rounded summary is 93.8\\%, bias is -0.250, other is 0.750.\n"
        "\\end{document}\n",
        encoding="utf-8",
    )
    disc_verdicts, unres = nt.run_discovery_scan(tex_fp, [res_csv])
    assert unres == []
    disc = {v.displayed: v.status for v in disc_verdicts}
    assert "0.250" not in disc
    assert disc["93.84%"] == "CANDIDATE_UNIQUE"
    assert disc["93.8%"] == "AMBIGUOUS"  # 1-decimal p_coinc=0.10 >= 0.05 requires explicit trace.json selector
    assert disc["-0.250"] == "UNMATCHED"
    assert disc["0.750"] == "UNMATCHED"

    manifest = tmp_path / "trace.json"
    manifest.write_text(
        json.dumps(
            {
                "numbers": [
                    {
                        "id": "m1",
                        "path": "main.tex",
                        "displayed": "93.8\\%",
                        "source": "cov.csv",
                        "select": {"method": "PK", "n": "200"},
                        "column": "val",
                        "transform": "percent",
                        "decimals": 1,
                        "macro": "CovPKPct",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    verdicts, macros = nt.verify_trace_manifest(manifest, tmp_path)
    assert verdicts[0].status == "ROUNDING_CONSISTENT"
    assert macros["CovPKPct"] == "93.8\\%"


def test_code_release_audit_and_anonymize_zip(tmp_path: pathlib.Path):
    ra = _load_script("code-release", "release_audit.py")
    anon = _load_script("code-release", "anonymize_code.py")

    repo = tmp_path / "code_repo"
    repo.mkdir()
    subprocess.run(["git", "init"], cwd=str(repo), check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "SecretAuthor"], cwd=str(repo), check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "secret@univ.edu"], cwd=str(repo), check=True, capture_output=True)

    # Docstring math Unicode (θ, σ) must NOT trigger CR102, while CJK comment & Windows/POSIX hardcoded paths DO trigger!
    lib_py = repo / "estimator.py"
    lib_py.write_text(
        '"""Compute estimator for θ and σ ≤ 1."""\n'
        "import numpy as np\n"
        "# 这里是中文调试注释\n"
        'DATA = "/Users/alice/data.csv"\n'
        'WIN_DATA = r"C:\\Users\\Alice\\data.csv"\n'
        "def draw():\n"
        "    return np.random.normal()\n",
        encoding="utf-8",
    )
    issues = ra.audit_repository(repo, profile="jasa-acs")
    rule_ids = {i.rule_id for i in issues}
    assert {"CR101", "CR102", "CR103", "CR104", "CR201"}.issubset(rule_ids)
    cr101_lines = sorted(i.line for i in issues if i.rule_id == "CR101")
    assert cr101_lines == [4, 5]
    # Only line 3 comment triggers CR102, NOT line 1 math Unicode docstring!
    cr102_lines = [i.line for i in issues if i.rule_id == "CR102"]
    assert cr102_lines == [3]

    # Now make a clean tracked file + an untracked .env file, and verify anonymize_code:
    # 1) Fails if tracked file contains git user.name "SecretAuthor"
    clean_py = repo / "clean.py"
    clean_py.write_text("# Created by SecretAuthor\nx = 1\n", encoding="utf-8")
    lib_py.unlink()
    (repo / ".env").write_text("SECRET_EMAIL=secret@univ.edu\n", encoding="utf-8")
    subprocess.run(["git", "add", "clean.py"], cwd=str(repo), check=True, capture_output=True)

    out_zip = tmp_path / "anon.zip"
    with pytest.raises(ValueError, match="Anonymity verification failed"):
        anon.build_anonymous_zip(repo, out_zip)
    assert not out_zip.exists()

    # 2) Fix tracked file; untracked .env is ignored by default and clean .zip is written!
    clean_py.write_text("def run_simulation(seed: int = 42) -> int:\n    return seed\n", encoding="utf-8")
    n_packed = anon.build_anonymous_zip(repo, out_zip)
    assert n_packed == 1
    with zipfile.ZipFile(out_zip, "r") as zf:
        assert zf.namelist() == ["code_supplement/clean.py"]


def test_evidence_lock_math_table_cell_swap_and_delta_multiplicity():
    sys.path.insert(0, str(REPO_ROOT / "skills" / "academic-writing" / "scripts"))
    from aw_lint.evidence import compare_documents
    from aw_lint.lexer import lex_tex

    orig = "\\begin{document}\n\\begin{tabular}{lc}\nAlpha & $0.80$ \\\\\nBeta & $0.90$ \\\\\n\\end{tabular}\n\\end{document}\n"
    swapped = "\\begin{document}\n\\begin{tabular}{lc}\nAlpha & $0.90$ \\\\\nBeta & $0.80$ \\\\\n\\end{tabular}\n\\end{document}\n"
    cmp_swap = compare_documents([lex_tex(orig, "tab.tex")], [lex_tex(swapped, "tab.tex")])
    assert cmp_swap.has_integrity_changes
    tab_diff = next(d for d in cmp_swap.diffs if d.name == "table_row_bindings")
    assert tab_diff.changed

    # 1-to-1 multiplicity: declaring one "-" ["0.95"] -> "+" ["0.94"] must NOT allow mutating TWO "0.95"s!
    orig_two = "\\begin{document}\nCoverage is 0.95 in Setting 1 and 0.95 in Setting 2.\n\\end{document}\n"
    rep_two = "\\begin{document}\nCoverage is 0.94 in Setting 1 and 0.94 in Setting 2.\n\\end{document}\n"
    cmp_mult = compare_documents(
        [lex_tex(orig_two, "sim.tex")],
        [lex_tex(rep_two, "sim.tex")],
        declared_deltas={"numeric_literals": {"-": ["0.95"], "+": ["0.94"]}},
    )
    assert cmp_mult.has_integrity_changes

    # Mutating ONE "0.95" -> "0.94" while keeping the second "0.95" MUST pass without needing allow_numeric_reorder!
    rep_one = "\\begin{document}\nCoverage is 0.94 in Setting 1 and 0.95 in Setting 2.\n\\end{document}\n"
    cmp_one = compare_documents(
        [lex_tex(orig_two, "sim.tex")],
        [lex_tex(rep_one, "sim.tex")],
        declared_deltas={"numeric_literals": {"-": ["0.95"], "+": ["0.94"]}},
    )
    assert not cmp_one.has_integrity_changes

