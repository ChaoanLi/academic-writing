#!/usr/bin/env python3
r"""Manuscript exposition linter and evidence-preservation checker (.tex & .md).

Exit codes:
  0  Completed without triggering failure threshold.
  1  Strict check or evidence-preservation parity check failed.
  2  CLI usage error.
  3  File missing, encoding error, or unresolved inputs under --strict.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from aw_lint import __version__
from aw_lint.evidence import EvidenceComparison, compare_documents
from aw_lint.lexer import lex_file
from aw_lint.profiles import get_profile, load_profiles
from aw_lint.rules import analyze_documents

EXIT_OK = 0
EXIT_FINDINGS = 1
EXIT_USAGE = 2
EXIT_IO_OR_PARSE = 3


def _configure_utf8() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")


def _print_human_report(report: dict, own_only: bool = False) -> None:
    m = report["metrics"]
    cov = report["coverage"]
    print("=" * 74)
    print(f"MANUSCRIPT EXPOSITION REPORT (profile: {report['profile']})")
    print(f"Files scanned ({len(cov['files_scanned'])}): {', '.join(cov['files_scanned'])}")
    if cov["unresolved_inputs"]:
        print(f"[UNVERIFIED INPUTS] {len(cov['unresolved_inputs'])}: {'; '.join(cov['unresolved_inputs'])}")
    print("=" * 74)

    mean_s = f"{m['mean_sentence_words']:.1f}" if m["mean_sentence_words"] is not None else "n/a"
    sd_s = f"{m['sd_sentence_words']:.1f}" if m["sd_sentence_words"] is not None else "n/a"
    wph = f"{m['words_per_heading']:.0f}" if m["words_per_heading"] is not None else "n/a"
    semi_r = f"{m['semicolons_per_1k']:.2f}" if m["semicolons_per_1k"] is not None else "n/a"
    emd_r = f"{m['emdashes_per_1k']:.2f}" if m["emdashes_per_1k"] is not None else "n/a"
    h = m["headings"]

    print(f"Prose words: {m['prose_words']:,} | Sentences: {m['sentences']:,} | Mean len: {mean_s} (SD={sd_s})")
    print(
        f"Headings: sec={h['section']}, subsec={h['subsection']}, subsub={h['subsubsection']}, "
        f"paragraph={h['paragraph']} | bold-list-items={m['bold_list_items']} | words/heading={wph}"
    )
    print(f"Punctuation: prose semicolons={m['semicolons']} ({semi_r}/1k) | em-dashes={m['emdashes']} ({emd_r}/1k)")
    print(
        f"References: citations={m['citations_total']} ({m['citations_unique']} unique) | "
        f"labels={m['labels_total']} ({m['labels_unique']} unique)"
    )

    shown = [f for f in report["findings"] if not (own_only and f["tag"] == "PROT")]
    if not shown:
        print("\nFindings: 0 (no issues flagged under active profile).")
        return

    print(f"\nFindings ({len(shown)} shown):")
    for f in shown[:60]:
        loc = f"{pathlib.Path(f['path']).name}:{f['line']}:{f['column']}"
        match_str = f" [{f['match']}]" if f["match"] else ""
        print(f"  {f['tag']} {f['severity']:<7s} {f['rule_id']} {loc}{match_str} - {f['message']}")
    if len(shown) > 60:
        print(f"  ... ({len(shown) - 60} additional findings omitted; use --json for full output)")


def _print_comparison(comp: EvidenceComparison, before_rep: dict, after_rep: dict) -> None:
    print("=" * 74)
    print("BEFORE vs. AFTER EVIDENCE & STYLE SCORECARD")
    print("=" * 74)
    bm, am = before_rep["metrics"], after_rep["metrics"]

    def fmt(val, digits: int = 0) -> str:
        if val is None:
            return "n/a"
        return f"{val:,.{digits}f}"

    rows = [
        ("Prose words", fmt(bm["prose_words"]), fmt(am["prose_words"])),
        ("Words / heading", fmt(bm["words_per_heading"]), fmt(am["words_per_heading"])),
        ("Subsubsections", str(bm["headings"]["subsubsection"]), str(am["headings"]["subsubsection"])),
        ("Paragraph headings", str(bm["headings"]["paragraph"]), str(am["headings"]["paragraph"])),
        ("Semicolons / 1k words", fmt(bm["semicolons_per_1k"], 2), fmt(am["semicolons_per_1k"], 2)),
        ("Em-dashes / 1k words", fmt(bm["emdashes_per_1k"], 2), fmt(am["emdashes_per_1k"], 2)),
        ("Flagged findings", str(len(before_rep["findings"])), str(len(after_rep["findings"]))),
    ]
    print(f"{'Metric':<28s} | {'Before':>12s} | {'After':>12s}")
    print("-" * 58)
    for label, b_v, a_v in rows:
        print(f"{label:<28s} | {b_v:>12s} | {a_v:>12s}")
    print("-" * 58)

    if comp.format_mismatch:
        print("[ALERT] File format mismatch between BEFORE and AFTER inputs.")
    if comp.protected_modified:
        print("[ALERT] Protected text range (% aw:protect-begin ... end) was modified!")
    if comp.input_order_changed:
        print("[ALERT] \\input / \\include file sequence changed.")
    if comp.unresolved_before or comp.unresolved_after:
        print(f"[ALERT] Unresolved inputs prevented complete project check: {comp.unresolved_before + comp.unresolved_after}")

    for d in comp.diffs:
        if d.changed:
            print(f"[DIFF] {d.name}:")
            if d.removed:
                print(f"    Removed/decreased: {d.removed}")
            if d.added:
                print(f"    Added/increased:   {d.added}")

    if not comp.has_integrity_changes:
        print(
            "[PASS] No changes detected in tracked evidence inventories "
            "(citations, labels, cross-refs, math expressions, numeric literals, theorem envs, protected text)."
        )
        print("       Limitation: Semantic mathematical equivalence and claim validity require author review.")


def main(argv: list[str] | None = None) -> int:
    _configure_utf8()
    profiles_data = load_profiles()
    valid_profiles = sorted(profiles_data.get("profiles", {}).keys())

    parser = argparse.ArgumentParser(
        description="LaTeX- and Markdown-aware exposition linter and evidence-preservation auditor."
    )
    parser.add_argument("files", nargs="+", help="Manuscript path(s) (.tex, .md, .Rmd, .qmd); pass two paths with --compare")
    parser.add_argument("--profile", choices=valid_profiles, default=profiles_data.get("default_profile", "stats-journal"))
    parser.add_argument("--compare", action="store_true", help="Compare BEFORE and AFTER manuscripts for evidence parity")
    parser.add_argument("--follow-inputs", action="store_true", help="Recursively follow \\input and \\include within project root")
    parser.add_argument("--own-only", action="store_true", help="Hide findings inside protected (% aw:protect) ranges")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero on ERROR/WARNING findings or --compare evidence diffs")
    parser.add_argument("--encoding", default="utf-8-sig", help="File encoding (default: utf-8-sig)")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON to stdout")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    args = parser.parse_args(argv)
    profile_name, profile = get_profile(args.profile)

    try:
        if args.compare:
            if len(args.files) != 2:
                print("Error: --compare requires exactly two paths: <before> <after>.", file=sys.stderr)
                return EXIT_USAGE
            p_before, p_after = pathlib.Path(args.files[0]), pathlib.Path(args.files[1])
            if not p_before.exists() or not p_after.exists():
                missing = str(p_before if not p_before.exists() else p_after)
                print(f"Error: file not found: {missing}", file=sys.stderr)
                return EXIT_IO_OR_PARSE

            b_docs, b_unres = lex_file(p_before, encoding=args.encoding, follow_inputs=args.follow_inputs)
            a_docs, a_unres = lex_file(p_after, encoding=args.encoding, follow_inputs=args.follow_inputs)
            b_rep = analyze_documents(b_docs, profile_name, profile, b_unres)
            a_rep = analyze_documents(a_docs, profile_name, profile, a_unres)
            comp = compare_documents(b_docs, a_docs, b_unres, a_unres)

            if args.json:
                payload = {
                    "schema_version": "1.0",
                    "mode": "compare",
                    "evidence_changed": comp.has_integrity_changes,
                    "format_mismatch": comp.format_mismatch,
                    "protected_modified": comp.protected_modified,
                    "input_order_changed": comp.input_order_changed,
                    "inventory_diffs": [
                        {"inventory": d.name, "removed": d.removed, "added": d.added}
                        for d in comp.diffs
                        if d.changed
                    ],
                    "before": b_rep,
                    "after": a_rep,
                }
                print(json.dumps(payload, indent=2, ensure_ascii=False))
            else:
                _print_comparison(comp, b_rep, a_rep)
                print()
                _print_human_report(a_rep, own_only=args.own_only)

            if args.strict:
                if b_unres or a_unres:
                    return EXIT_IO_OR_PARSE
                after_errors = any(
                    f["severity"] in {"ERROR", "WARNING"} and f["tag"] == "OWN"
                    for f in a_rep["findings"]
                )
                if comp.has_integrity_changes or after_errors:
                    return EXIT_FINDINGS
            return EXIT_OK

        # Single or multi-target audit mode
        reports = []
        any_unres = False
        any_strict_fail = False
        for raw_p in args.files:
            fp = pathlib.Path(raw_p)
            if not fp.exists():
                print(f"Error: file not found: {fp}", file=sys.stderr)
                return EXIT_IO_OR_PARSE
            docs, unres = lex_file(fp, encoding=args.encoding, follow_inputs=args.follow_inputs)
            rep = analyze_documents(docs, profile_name, profile, unres)
            reports.append(rep)
            if unres:
                any_unres = True
            if any(f["severity"] in {"ERROR", "WARNING"} and f["tag"] == "OWN" for f in rep["findings"]):
                any_strict_fail = True

        if args.json:
            out = reports[0] if len(reports) == 1 else {"schema_version": "1.0", "reports": reports}
            print(json.dumps(out, indent=2, ensure_ascii=False))
        else:
            for idx, rep in enumerate(reports):
                if idx > 0:
                    print()
                _print_human_report(rep, own_only=args.own_only)

        if args.strict:
            if any_unres:
                return EXIT_IO_OR_PARSE
            if any_strict_fail:
                return EXIT_FINDINGS
        return EXIT_OK

    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return EXIT_IO_OR_PARSE


if __name__ == "__main__":
    sys.exit(main())
