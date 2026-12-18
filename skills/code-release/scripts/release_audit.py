#!/usr/bin/env python3
"""Audit a Python/R research code repository against JASA ACS and NeurIPS reproducibility rules."""
from __future__ import annotations

import argparse
import ast
import io
import json
import pathlib
import re
import sys
import tokenize
from dataclasses import asdict, dataclass

ABS_PATH_RE = re.compile(
    r"(?:[A-Za-z]:[\\/]+(?:Users|home|Documents|Desktop)[\\/]+|/(?:Users|home)/[A-Za-z0-9._-]+/)",
    re.I,
)
CJK_RE = re.compile(r"[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]")
SECRET_RE = re.compile(
    r"\b(?:sk-[A-Za-z0-9]{20,}|gh[pousr]_[A-Za-z0-9]{24,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z\-_]{35})\b"
)
ENTRYPOINT_NAMES = {"main.py", "run.py", "run_all.py", "reproduce.py", "train.py", "evaluate.py", "cli.py"}
SKIP_DIRS = {".git", "__pycache__", ".venv", "venv", "env", "node_modules", ".pytest_cache", "build", "dist"}


@dataclass(frozen=True)
class AuditIssue:
    rule_id: str
    severity: str
    path: str
    line: int
    message: str


def _is_entrypoint_py(path: pathlib.Path, source: str) -> bool:
    if path.name.lower() in ENTRYPOINT_NAMES or path.name.lower().startswith(("run_", "exp_", "script_")):
        return True
    return "__main__" in source


def _scan_python_file(fp: pathlib.Path, rel: str, issues: list[AuditIssue]) -> tuple[bool, bool]:
    """Return (uses_rng, sets_seed)."""
    src = fp.read_text(encoding="utf-8", errors="replace")
    uses_rng = False
    sets_seed = False

    for line_no, line in enumerate(src.splitlines(), start=1):
        if SECRET_RE.search(line):
            issues.append(AuditIssue("CR106", "ERROR", rel, line_no, "Potential hardcoded API key or secret token."))

    # Tokenize for comments & identifiers (CR102) without penalizing math Unicode in docstrings!
    try:
        tok_stream = list(tokenize.generate_tokens(io.StringIO(src).readline))
        for tok in tok_stream:
            if tok.type == tokenize.COMMENT and CJK_RE.search(tok.string):
                issues.append(AuditIssue("CR102", "REVIEW", rel, tok.start[0], "Non-English (CJK) characters in comment; translate to English for international review."))
            elif tok.type == tokenize.NAME and CJK_RE.search(tok.string):
                issues.append(AuditIssue("CR102", "REVIEW", rel, tok.start[0], f"Non-English identifier {tok.string!r}; rename to ASCII identifier."))
    except (tokenize.TokenError, IndentationError):
        pass

    is_entry = _is_entrypoint_py(fp, src)
    try:
        tree = ast.parse(src, filename=rel)
    except SyntaxError as exc:
        issues.append(AuditIssue("CR100", "ERROR", rel, exc.lineno or 1, f"Python syntax error: {exc.msg}"))
        return False, False

    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            if ABS_PATH_RE.search(node.value):
                issues.append(AuditIssue("CR101", "ERROR", rel, getattr(node, "lineno", 1), f"Hardcoded machine path {node.value[:60]!r}; use relative paths."))
        elif isinstance(node, ast.Call):
            fn_name = _call_name(node.func)
            ln = getattr(node, "lineno", 1)
            if fn_name in {"breakpoint", "pdb.set_trace", "ipdb.set_trace"}:
                issues.append(AuditIssue("CR105", "REVIEW", rel, ln, f"Debug call {fn_name}() left in source."))
            if not is_entry and fn_name == "print":
                issues.append(AuditIssue("CR105", "REVIEW", rel, ln, "print() inside library module; move progress logging to top-level runner or logging module."))
            if any(
                fn_name.startswith(p)
                for p in ("np.random.", "numpy.random.", "random.random", "random.gauss", "random.normalvariate", "random.choice", "random.sample", "torch.rand")
            ) or fn_name.endswith("default_rng"):
                uses_rng = True
                if fn_name.endswith(("seed", "manual_seed", "SeedSequence")):
                    sets_seed = True
                elif fn_name.endswith("default_rng") and node.args:
                    sets_seed = True
            if fn_name.endswith(("seed", "manual_seed", "seed_everything", "SeedSequence")):
                sets_seed = True
            for kw in node.keywords:
                if kw.arg in {"seed", "random_state"} and not (isinstance(kw.value, ast.Constant) and kw.value.value is None):
                    sets_seed = True

    return uses_rng, sets_seed


def _call_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        parent = _call_name(node.value)
        return f"{parent}.{node.attr}" if parent else node.attr
    return ""


def _scan_r_file(fp: pathlib.Path, rel: str, issues: list[AuditIssue]) -> tuple[bool, bool]:
    src = fp.read_text(encoding="utf-8", errors="replace")
    uses_rng = False
    sets_seed = False
    for ln, line in enumerate(src.splitlines(), start=1):
        if SECRET_RE.search(line):
            issues.append(AuditIssue("CR106", "ERROR", rel, ln, "Potential hardcoded API key or secret token."))
        code_part, _, comment_part = line.partition("#")
        if comment_part and CJK_RE.search(comment_part):
            issues.append(AuditIssue("CR102", "REVIEW", rel, ln, "Non-English (CJK) characters in R comment."))
        if re.search(r"\bsetwd\s*\(", code_part) or ABS_PATH_RE.search(code_part):
            issues.append(AuditIssue("CR101", "ERROR", rel, ln, "setwd() or hardcoded machine path in R script; use project-relative paths."))
        if re.search(r"\bbrowser\s*\(", code_part):
            issues.append(AuditIssue("CR105", "REVIEW", rel, ln, "Debug browser() call left in R script."))
        if re.search(r"\b(?:rnorm|runif|rbinom|rpois|rexp|rt|sample)\s*\(", code_part):
            uses_rng = True
        if re.search(r"\bset\.seed\s*\(", code_part):
            sets_seed = True
    return uses_rng, sets_seed


def _extract_paper_floats(paper_tex: pathlib.Path) -> tuple[int, int]:
    if not paper_tex.is_file():
        return 0, 0
    txt = paper_tex.read_text(encoding="utf-8", errors="ignore")
    figs = len(re.findall(r"\\begin\s*\{\s*figure\*?\s*\}", txt))
    tabs = len(re.findall(r"\\begin\s*\{\s*table\*?\s*\}", txt))
    return figs, tabs


def audit_repository(repo_dir: pathlib.Path, profile: str = "jasa-acs", paper_tex: pathlib.Path | None = None) -> list[AuditIssue]:
    issues: list[AuditIssue] = []
    root = repo_dir.resolve()
    any_rng_files: list[str] = []
    any_seed_set = False

    for fp in sorted(root.rglob("*")):
        if not fp.is_file() or any(p in SKIP_DIRS for p in fp.parts):
            continue
        rel = fp.relative_to(root).as_posix()
        if fp.name == ".env":
            issues.append(AuditIssue("CR106", "ERROR", rel, 1, ".env file present inside repository; exclude from release."))
        elif fp.suffix.lower() == ".py":
            u_rng, s_seed = _scan_python_file(fp, rel, issues)
            if u_rng:
                any_rng_files.append(rel)
            if s_seed:
                any_seed_set = True
        elif fp.suffix.lower() == ".r":
            u_rng, s_seed = _scan_r_file(fp, rel, issues)
            if u_rng:
                any_rng_files.append(rel)
            if s_seed:
                any_seed_set = True
        elif fp.suffix.lower() == ".ipynb":
            try:
                nb = json.loads(fp.read_text(encoding="utf-8"))
                cells = nb.get("cells", [])
                has_outputs = any(bool(c.get("outputs")) for c in cells if c.get("cell_type") == "code")
                exec_nums = [c.get("execution_count") for c in cells if c.get("cell_type") == "code" and c.get("execution_count") is not None]
                if has_outputs or (exec_nums and exec_nums != list(range(1, len(exec_nums) + 1))):
                    issues.append(AuditIssue("CR107", "REVIEW", rel, 1, "Notebook contains saved cell outputs or out-of-order execution counts; verify clean restart-and-run-all."))
            except Exception:
                pass

    if any_rng_files and not any_seed_set:
        issues.append(
            AuditIssue(
                "CR104",
                "REVIEW",
                any_rng_files[0],
                1,
                f"Stochastic RNG calls detected across {len(any_rng_files)} file(s) without visible seed initialization.",
            )
        )

    # Dependency manifest check (CR103)
    req_txt = root / "requirements.txt"
    has_lock = any((root / fn).is_file() for fn in ("uv.lock", "poetry.lock", "Pipfile.lock", "renv.lock", "environment.yml", "pyproject.toml"))
    if req_txt.is_file():
        lines = [ln.strip() for ln in req_txt.read_text(encoding="utf-8", errors="ignore").splitlines() if ln.strip() and not ln.strip().startswith("#")]
        unpinned = [ln for ln in lines if not any(op in ln for op in ("==", ">=", "~=", "@"))]
        if unpinned:
            issues.append(AuditIssue("CR103", "WARNING", "requirements.txt", 1, f"{len(unpinned)} dependency line(s) lack version pins (e.g. {unpinned[0]!r})."))
    elif not has_lock:
        issues.append(AuditIssue("CR103", "WARNING", ".", 1, "No dependency manifest found (requirements.txt, pyproject.toml, environment.yml, or renv.lock)."))

    # README, reproduction mapping, runtime disclosure, LICENSE, CITATION.cff
    readme_fp = next((root / nm for nm in ("README.md", "README.rst", "readme.md") if (root / nm).is_file()), None)
    repro_csv = root / "reproduction-map.csv"
    if readme_fp is None:
        issues.append(AuditIssue("CR201", "ERROR", "README.md", 1, "Missing README.md with installation and figure/table reproduction instructions."))
    else:
        r_txt = readme_fp.read_text(encoding="utf-8", errors="ignore")
        has_fig_tab_map = repro_csv.is_file() or bool(re.search(r"\b(?:Figure|Fig\.|Table)\s*1\b", r_txt, re.I))
        if not has_fig_tab_map:
            sev = "ERROR" if profile == "jasa-acs" else "WARNING"
            issues.append(AuditIssue("CR201", sev, readme_fp.name, 1, "README lacks an explicit Figure/Table -> script reproduction mapping (and no reproduction-map.csv found)."))
        if paper_tex is not None and paper_tex.is_file():
            n_figs, n_tabs = _extract_paper_floats(paper_tex)
            for k in range(1, n_figs + 1):
                if not re.search(rf"\b(?:Figure|Fig\.?)\s*{k}\b", r_txt, re.I) and not repro_csv.is_file():
                    issues.append(AuditIssue("CR201", "WARNING", readme_fp.name, 1, f"Paper contains Figure {k}, which is not mentioned in {readme_fp.name}."))
            for k in range(1, n_tabs + 1):
                if not re.search(rf"\bTable\s*{k}\b", r_txt, re.I) and not repro_csv.is_file():
                    issues.append(AuditIssue("CR201", "WARNING", readme_fp.name, 1, f"Paper contains Table {k}, which is not mentioned in {readme_fp.name}."))
        if not re.search(r"\b(?:runtime|minutes?|hours?|seconds?|CPU|GPU|RAM|compute)\b", r_txt, re.I):
            issues.append(AuditIssue("CR202", "WARNING", readme_fp.name, 1, "README does not state expected compute hardware or approximate runtime."))

    if profile != "double-blind":
        if not any((root / nm).is_file() for nm in ("LICENSE", "LICENSE.txt", "LICENSE.md")):
            issues.append(AuditIssue("CR203", "WARNING", "LICENSE", 1, "Missing LICENSE file for public/archival release."))
        if not (root / "CITATION.cff").is_file():
            issues.append(AuditIssue("CR204", "INFO", "CITATION.cff", 1, "Consider adding CITATION.cff for GitHub & Zenodo software citation."))

    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit a research code repository for JASA ACS / NeurIPS reproducibility.")
    parser.add_argument("repo_dir", help="Path to research code repository")
    parser.add_argument("--profile", default="jasa-acs", choices=["jasa-acs", "neurips", "double-blind"])
    parser.add_argument("--paper", help="Optional path to main .tex manuscript for Figure/Table coverage check")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any ERROR or WARNING finding is present")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    r_dir = pathlib.Path(args.repo_dir)
    if not r_dir.is_dir():
        print(f"Error: directory not found: {r_dir}", file=sys.stderr)
        return 3
    p_tex = pathlib.Path(args.paper) if args.paper else None
    issues = audit_repository(r_dir, profile=args.profile, paper_tex=p_tex)

    if args.json:
        print(json.dumps({"schema_version": "1.0", "profile": args.profile, "issues": [asdict(i) for i in issues]}, indent=2, ensure_ascii=False))
    else:
        if not issues:
            print(f"[PASS] {r_dir}: 0 reproducibility issues under profile {args.profile!r}.")
        for iss in issues:
            print(f"[{iss.severity:<7s}] {iss.rule_id} {iss.path}:{iss.line} — {iss.message}")

    if args.strict and any(i.severity in {"ERROR", "WARNING"} for i in issues):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
