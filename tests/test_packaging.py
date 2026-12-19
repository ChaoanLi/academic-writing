"""Packaging, multi-skill manifest, version-parity, vendor-sync, and README example tests."""
from __future__ import annotations

import json
import pathlib
import re
import shutil
import subprocess
import sys

from aw_lint import __version__
from aw_lint.evidence import compare_documents
from aw_lint.lexer import lex_tex

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILLS_ROOT = REPO_ROOT / "skills"
EXPECTED_SKILLS = {"academic-writing", "paper-workbench", "paper-rigor", "code-release"}


def test_four_skills_frontmatter_and_no_hardcoded_user_paths():
    found = {p.name for p in SKILLS_ROOT.iterdir() if p.is_dir() and (p / "SKILL.md").is_file()}
    assert found == EXPECTED_SKILLS

    descriptions: list[str] = []
    for s_name in sorted(EXPECTED_SKILLS):
        s_dir = SKILLS_ROOT / s_name
        skill_md = (s_dir / "SKILL.md").read_text(encoding="utf-8")
        assert skill_md.startswith("---\n")
        end_fm = skill_md.find("\n---\n", 4)
        assert end_fm > 0
        fm = skill_md[4:end_fm]
        assert f"name: {s_name}" in fm
        assert "description:" in fm
        assert len(fm) <= 1200
        descriptions.append(fm)

        for md_file in s_dir.rglob("*.md"):
            content = md_file.read_text(encoding="utf-8")
            assert not re.search(
                r"[A-Za-z]:[\\/]Users[\\/](?!\.\.\.|<|alice\b|Alice\b|user\b)[A-Za-z0-9._-]+"
                r"|/Users/(?!\.\.\.|<|alice\b|Alice\b|user\b)[A-Za-z0-9._-]+/",
                content,
            )

    # Disjoint descriptions across all 4 skills
    assert len(set(descriptions)) == 4


def test_markdown_relative_links_exist_across_repo():
    link_re = re.compile(r"\[[^\]]+\]\((?!https?://|mailto:|#)([^)]+)\)")
    img_re = re.compile(r'src="([^"]+)"')
    md_targets = list(SKILLS_ROOT.rglob("*.md")) + [
        REPO_ROOT / "README.md",
        REPO_ROOT / "README.zh-CN.md",
        REPO_ROOT / "AGENTS.md",
        REPO_ROOT / "CAPABILITIES.md",
        REPO_ROOT / "MIGRATION.md",
        REPO_ROOT / "CHANGELOG.md",
        REPO_ROOT / "docs" / "LAYERED_WRITING_CONSTRAINTS.md",
        REPO_ROOT / "benchmarks" / "README.md",
        REPO_ROOT / "examples" / "before-after-walkthrough.md",
    ]
    for md_file in md_targets:
        assert md_file.exists(), f"Missing doc file {md_file}"
        txt = md_file.read_text(encoding="utf-8")
        for m in link_re.finditer(txt):
            rel = m.group(1).split("#")[0].strip()
            if not rel:
                continue
            target = (md_file.parent / rel).resolve()
            assert target.exists(), f"Broken link {rel!r} in {md_file}"
        for m_img in img_re.finditer(txt):
            rel_img = m_img.group(1).strip()
            if rel_img.startswith(("http://", "https://")):
                continue
            target_img = (md_file.parent / rel_img).resolve()
            assert target_img.exists(), f"Broken image src {rel_img!r} in {md_file}"


def test_version_parity_across_manifests_and_vendor_sync():
    ver = __version__
    for rel_json in ("plugin.json", ".codex-plugin/plugin.json", ".claude-plugin/plugin.json"):
        data = json.loads((REPO_ROOT / rel_json).read_text(encoding="utf-8"))
        assert data["version"] == ver, f"Version mismatch in {rel_json}"

    mkt = json.loads((REPO_ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    assert mkt["plugins"][0]["version"] == ver

    pyproject = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert f'version = "{ver}"' in pyproject
    cff = (REPO_ROOT / "CITATION.cff").read_text(encoding="utf-8")
    assert f'version: "{ver}"' in cff

    # Verify vendored copies and generated L0-L5 constraint docs are byte-identical
    res = subprocess.run(
        [sys.executable, str(REPO_ROOT / "tools" / "sync_vendor.py"), "--check"],
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, res.stderr
    res_doc = subprocess.run(
        [sys.executable, str(REPO_ROOT / "tools" / "generate_constraint_docs.py"), "--check"],
        capture_output=True,
        text=True,
    )
    assert res_doc.returncode == 0, res_doc.stderr


def test_standalone_skill_copy_executes_without_parent_repo(tmp_path: pathlib.Path):
    """Simulate `npx skills add --skill paper-workbench` into an isolated empty directory."""
    isolated = tmp_path / "isolated_workbench"
    shutil.copytree(SKILLS_ROOT / "paper-workbench", isolated)
    res = subprocess.run(
        [sys.executable, str(isolated / "scripts" / "apply_decisions.py"), "--help"],
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0


def test_readme_example_a_strictly_passes_evidence_comparator():
    before = r"""
    \begin{document}
    It is worth noting that in computer experiments, calibration plays a pivotal role
    in estimating $\theta \in \Theta$ \cite{wahba1990spline}; moreover, under Assumptions 1--3,
    empirical coverage is 0.938 over 500 replications.
    \end{document}
    """
    after = r"""
    \begin{document}
    In computer experiments, calibration estimates $\theta \in \Theta$ \cite{wahba1990spline}.
    Under Assumptions 1 to 3, empirical coverage is 0.938 over 500 replications.
    \end{document}
    """
    comp = compare_documents([lex_tex(before)], [lex_tex(after)])
    assert not comp.has_integrity_changes


def test_capabilities_registry_matches_live_code_and_tests():
    import importlib
    import importlib.util

    cap_path = REPO_ROOT / "CAPABILITIES.md"
    assert cap_path.is_file()
    rows = [ln for ln in cap_path.read_text(encoding="utf-8").splitlines() if ln.strip().startswith("| AW-")]
    assert len(rows) >= 8
    for row in rows:
        cols = [c.strip().strip("`") for c in row.strip().strip("|").split("|")]
        assert len(cols) == 5, f"Malformed row: {row}"
        _aid, _desc, file_rel, sym_name, test_ref = cols
        src_path = (REPO_ROOT / file_rel).resolve()
        assert src_path.is_file(), f"Missing file {file_rel} declared in CAPABILITIES.md"
        if "/aw_lint/" in file_rel.replace("\\", "/"):
            mod = importlib.import_module(f"aw_lint.{src_path.stem}")
        else:
            spec = importlib.util.spec_from_file_location(f"_cap_{_aid.replace('-', '_')}", str(src_path))
            assert spec is not None and spec.loader is not None
            mod = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = mod
            spec.loader.exec_module(mod)
        assert hasattr(mod, sym_name), f"Missing symbol {sym_name} in {file_rel}"

        t_file_rel, t_fn = test_ref.split("::")
        t_path = (REPO_ROOT / t_file_rel).resolve()
        assert t_path.is_file(), f"Missing test file {t_file_rel} declared in CAPABILITIES.md"
        t_spec = importlib.util.spec_from_file_location(f"_cap_t_{_aid.replace('-', '_')}", str(t_path))
        assert t_spec is not None and t_spec.loader is not None
        t_mod = importlib.util.module_from_spec(t_spec)
        sys.modules[t_spec.name] = t_mod
        t_spec.loader.exec_module(t_mod)
        assert hasattr(t_mod, t_fn), f"Missing test {test_ref} declared in CAPABILITIES.md"
