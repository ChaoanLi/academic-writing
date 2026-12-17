"""Packaging, manifest, frontmatter, and relative-link integrity tests."""
from __future__ import annotations

import json
import pathlib
import re

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILL_DIR = REPO_ROOT / "skills" / "academic-writing"


def test_skill_frontmatter_and_no_hardcoded_user_paths():
    skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    assert skill_md.startswith("---\n")
    end_fm = skill_md.find("\n---\n", 4)
    assert end_fm > 0
    fm = skill_md[4:end_fm]
    assert "name: academic-writing" in fm
    assert "description:" in fm
    assert len(fm) <= 1200

    for md_file in SKILL_DIR.rglob("*.md"):
        content = md_file.read_text(encoding="utf-8")
        assert "C:\\Users\\" not in content
        assert "C:/Users/" not in content
        assert "/Users/" not in content


def test_skill_markdown_relative_links_exist():
    link_re = re.compile(r"\[[^\]]+\]\((?!https?://|mailto:|#)([^)]+)\)")
    img_re = re.compile(r'src="([^"]+)"')
    md_targets = list(SKILL_DIR.rglob("*.md")) + [
        REPO_ROOT / "README.md",
        REPO_ROOT / "README.zh-CN.md",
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


def test_plugin_manifests_valid_json():
    manifests = [
        REPO_ROOT / ".claude-plugin" / "plugin.json",
        REPO_ROOT / ".claude-plugin" / "marketplace.json",
        REPO_ROOT / ".agents" / "plugins" / "marketplace.json",
        SKILL_DIR / "assets" / "profiles.json",
    ]
    for mp in manifests:
        assert mp.exists(), f"Missing manifest {mp}"
        data = json.loads(mp.read_text(encoding="utf-8"))
        assert isinstance(data, dict)
