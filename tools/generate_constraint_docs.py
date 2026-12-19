#!/usr/bin/env python3
"""Compile `constraints/layered_constraints.json` into `docs/LAYERED_WRITING_CONSTRAINTS.md`.

Run with `--check` in CI to guarantee that the human-readable constraint book never drifts
from the canonical machine-readable L0-L5 ratchet specification.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
REGISTRY_JSON = REPO_ROOT / "constraints" / "layered_constraints.json"
OUT_MD = REPO_ROOT / "docs" / "LAYERED_WRITING_CONSTRAINTS.md"


def render_markdown(spec: dict) -> str:
    lines = [
        "# Six-Layer Monotonic Ratchet & Two-Sided Writing Constraints (`L0`–`L5`)",
        "",
        "> **Generated deterministically from [`../constraints/layered_constraints.json`](../constraints/layered_constraints.json).**",
        f"> Schema: `{spec['schema']}` · Version: `{spec['version']}`",
        "",
        "## Why Layered Monotonic Editing Exists",
        "",
        "Unconstrained multi-pass LLM editing causes **whack-a-mole regressions** and **over-defensive prose**:",
        "1. Asking an editor pass to *\"improve skimmability\"* chops a coherent Introduction into 7 `\\paragraph{Why...}` blocks and stuffs `$...$` symbols into an OpenReview Abstract.",
        "2. Asking a revision pass to *\"address a referee limitation\"* sprays defensive disclaimers across every section instead of recording one measured boundary.",
        "3. Asking a camera-ready pass to *\"squeeze 8.4 pages into 8.0 pages\"* injects desk-rejectable `\\vspace{-5mm}` hacks or drops a load-bearing quantifier from a theorem.",
        "",
        f"**Architecture:** `{spec['design_paradigm']}`. Every pass edits only its authorized layer `L_k`, freezes all lower-layer invariants `L_0..L_{{k-1}}` (requiring a PI-signed `reopen` ticket that invalidates higher-layer sign-offs if truth changes), enforces componentwise non-regression (`d'(r) <= d(r)`), and bounds stylistic habits inside **two-sided `[Floor, Ceiling]` envelopes**.",
        "",
        "---",
        "",
        "## The Six Editing Layers (`L0` -> `L5`)",
        "",
    ]
    for lay in spec["layers"]:
        lines.extend(
            [
                f"### `{lay['layer_id']}` — {lay['title']}",
                f"- **Authorized Edit Scope:** {lay['allowed_edit_scope']}",
                f"- **Frozen Lower-Layer Invariants:** {lay['frozen_from_below']}",
                f"- **Under-Steering Floor (Minimum Rigor / Clarity):** {lay['under_steering_floor']}",
                f"- **Over-Steering Ceiling (Anti-Defensive / Anti-Template Restraint):** {lay['over_steering_ceiling']}",
                "- **Authoritative Playbooks & Literature:**",
                *[f"  - {src}" for src in lay["canonical_sources"]],
                "",
            ]
        )

    lines.extend(
        [
            "---",
            "",
            "## Registered Automated Detectors (`AW701`–`AW814`)",
            "",
            "| Rule ID | Layer | Ratchet Kind | Protected Invariant / Two-Sided Check |",
            "| :--- | :---: | :---: | :--- |",
        ]
    )
    for r in spec["rules"]:
        lines.append(f"| `{r['id']}` | `{r['layer']}` | `{r['kind']}` | {r['summary']} |")

    lines.extend(
        [
            "",
            "---",
            "",
            "## CLI Usage (`audit_manuscript.py`)",
            "",
            "```bash",
            "# 1. Initialize L0 baseline lock before multi-pass editing",
            "python skills/academic-writing/scripts/audit_manuscript.py main.tex \\",
            "  --profile ml-conference --follow-inputs \\",
            "  --peer-tex-dir reviews/peers/tex_src --venue ICML \\",
            "  --ratchet-init reviews/.ratchet.lock.json",
            "",
            "# 2. Verify & advance after an L3 structure pass or L5 page-fit pass (blocks any L0..Lk regression!)",
            "python skills/academic-writing/scripts/audit_manuscript.py main.tex \\",
            "  --profile ml-conference --follow-inputs \\",
            "  --peer-tex-dir reviews/peers/tex_src --venue ICML \\",
            "  --ratchet-verify reviews/.ratchet.lock.json --layer L4 --ratchet-advance",
            "```",
            "",
        ]
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate or check docs/LAYERED_WRITING_CONSTRAINTS.md")
    parser.add_argument("--check", action="store_true", help="Exit non-zero if generated markdown differs from disk")
    args = parser.parse_args(argv)

    spec = json.loads(REGISTRY_JSON.read_text(encoding="utf-8"))
    expected = render_markdown(spec)
    if args.check:
        if not OUT_MD.is_file() or OUT_MD.read_text(encoding="utf-8") != expected:
            print("[DRIFT] docs/LAYERED_WRITING_CONSTRAINTS.md is out of sync with constraints/layered_constraints.json!", file=sys.stderr)
            return 1
        print("[OK] docs/LAYERED_WRITING_CONSTRAINTS.md matches canonical constraint registry.")
        return 0

    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text(expected, encoding="utf-8", newline="\n")
    print(f"[GENERATED] {OUT_MD}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
