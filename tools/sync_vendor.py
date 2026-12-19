#!/usr/bin/env python3
"""Synchronize vendored aw_lint and JSON schemas into standalone skill directories.

Ensures every skill in skills/* runs completely standalone when installed individually
via `npx skills add ChaoanLi/academic-writing --skill <name>`.
"""
from __future__ import annotations

import argparse
import hashlib
import pathlib
import shutil
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
CANONICAL_AW_LINT = REPO_ROOT / "skills" / "academic-writing" / "scripts" / "aw_lint"
CANONICAL_ASSETS = REPO_ROOT / "skills" / "academic-writing" / "assets"
CANONICAL_SCHEMAS = REPO_ROOT / "schemas"

VENDOR_TARGETS = [
    REPO_ROOT / "skills" / "paper-workbench" / "scripts" / "_vendor" / "aw_lint",
    REPO_ROOT / "skills" / "paper-rigor" / "scripts" / "_vendor" / "aw_lint",
]
SCHEMA_TARGET = REPO_ROOT / "skills" / "paper-workbench" / "schemas"


def _sha256(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sync_all(check_only: bool = False) -> list[str]:
    mismatches: list[str] = []
    src_py = sorted(CANONICAL_AW_LINT.glob("*.py"))
    src_assets = sorted(CANONICAL_ASSETS.glob("*"))

    for vt in VENDOR_TARGETS:
        if not check_only:
            if vt.exists():
                shutil.rmtree(vt)
            vt.mkdir(parents=True, exist_ok=True)
            (vt / "_assets").mkdir(parents=True, exist_ok=True)
            for fp in src_py:
                shutil.copy2(fp, vt / fp.name)
            for ap in src_assets:
                if ap.is_file():
                    shutil.copy2(ap, vt / "_assets" / ap.name)
        else:
            for fp in src_py:
                dst = vt / fp.name
                if not dst.is_file() or _sha256(dst) != _sha256(fp):
                    mismatches.append(f"Vendor drift: {dst} != {fp}")
            for ap in src_assets:
                if ap.is_file():
                    dst = vt / "_assets" / ap.name
                    if not dst.is_file() or _sha256(dst) != _sha256(ap):
                        mismatches.append(f"Asset drift: {dst} != {ap}")

    src_schemas = sorted(CANONICAL_SCHEMAS.glob("*.json"))
    if not check_only:
        if SCHEMA_TARGET.exists():
            shutil.rmtree(SCHEMA_TARGET)
        SCHEMA_TARGET.mkdir(parents=True, exist_ok=True)
        for sp in src_schemas:
            shutil.copy2(sp, SCHEMA_TARGET / sp.name)
    else:
        for sp in src_schemas:
            dst = SCHEMA_TARGET / sp.name
            if not dst.is_file() or _sha256(dst) != _sha256(sp):
                mismatches.append(f"Schema drift: {dst} != {sp}")

    return mismatches


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sync or check vendored skill modules.")
    parser.add_argument("--check", action="store_true", help="Verify byte-parity without modifying files")
    args = parser.parse_args(argv)
    mismatches = sync_all(check_only=args.check)
    if mismatches:
        for m in mismatches:
            print(f"[DRIFT] {m}", file=sys.stderr)
        return 1
    print("[OK] Vendored modules and schemas are synchronized.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
