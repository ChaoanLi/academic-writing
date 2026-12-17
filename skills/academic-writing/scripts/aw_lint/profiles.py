"""Profile and standard-terminology loader (single source of truth for thresholds)."""
from __future__ import annotations

import json
import pathlib

SKILL_ROOT = pathlib.Path(__file__).resolve().parents[2]
ASSETS_DIR = SKILL_ROOT / "assets"


def load_profiles() -> dict:
    p = ASSETS_DIR / "profiles.json"
    return json.loads(p.read_text(encoding="utf-8"))


def get_profile(name: str | None = None) -> tuple[str, dict]:
    data = load_profiles()
    chosen = name or data.get("default_profile", "stats-journal")
    profiles = data.get("profiles", {})
    if chosen not in profiles:
        valid = ", ".join(sorted(profiles))
        raise ValueError(f"Unknown profile {chosen!r}. Valid profiles: {valid}")
    return chosen, profiles[chosen]


def load_standard_terms() -> set[str]:
    p = ASSETS_DIR / "standard-terms.txt"
    if not p.exists():
        return set()
    return {
        " ".join(line.strip().lower().split())
        for line in p.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    }
