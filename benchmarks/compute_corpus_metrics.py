#!/usr/bin/env python3
"""Compute descriptive exposition statistics on any local folder of LaTeX manuscripts.

Walks --corpus-dir for main .tex files (containing \\begin{document}), runs the canonical
aw_lint lexer and analyzer, and outputs anonymized aggregate statistics (pooled rate,
mean, median, IQR, min, max) so users can calibrate profiles.json to their own papers.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import statistics
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "skills" / "academic-writing" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from aw_lint import __version__
from aw_lint.lexer import lex_file
from aw_lint.profiles import get_profile
from aw_lint.rules import analyze_documents


def _quantiles_summary(vals: list[float]) -> dict:
    if not vals:
        return {}
    s = sorted(vals)
    n = len(s)
    med = statistics.median(s)
    if n >= 4:
        qs = statistics.quantiles(s, n=4, method="inclusive")
        q1, q3 = qs[0], qs[2]
    else:
        q1, q3 = s[0], s[-1]
    return {
        "n": n,
        "mean": round(sum(s) / n, 2),
        "median": round(med, 2),
        "q1": round(q1, 2),
        "q3": round(q3, 2),
        "iqr": round(q3 - q1, 2),
        "min": round(s[0], 2),
        "max": round(s[-1], 2),
    }


def _discover_main_tex_files(corpus_root: pathlib.Path) -> list[pathlib.Path]:
    mains: list[pathlib.Path] = []
    for tf in sorted(corpus_root.rglob("*.tex")):
        if "supp" in tf.stem.lower():
            continue
        txt = tf.read_text(encoding="utf-8", errors="replace")
        if "\\begin{document}" in txt:
            mains.append(tf)
    return mains


def summarize_records(records: list[dict]) -> dict:
    tot_words = sum(r["prose_words"] for r in records)
    tot_heads = sum(r["headings_total"] for r in records)
    tot_semis = sum(r["semicolons"] for r in records)
    tot_emds = sum(r["emdashes"] for r in records)
    return {
        "manuscript_count": len(records),
        "pooled_prose_words": tot_words,
        "pooled_words_per_heading": round(tot_words / max(1, tot_heads), 1),
        "pooled_semicolons_per_1k": round(tot_semis * 1000.0 / max(1, tot_words), 2),
        "pooled_emdashes_per_1k": round(tot_emds * 1000.0 / max(1, tot_words), 2),
        "zero_subsubsection_papers": sum(1 for r in records if r["subsubsections"] == 0),
        "zero_paragraph_heading_papers": sum(1 for r in records if r["paragraphs"] == 0),
        "zero_emdash_papers": sum(1 for r in records if r["emdashes"] == 0),
        "paper_level_words_per_heading": _quantiles_summary(
            [r["words_per_heading"] for r in records if r["words_per_heading"] is not None]
        ),
        "paper_level_semicolons_per_1k": _quantiles_summary(
            [r["semicolons_per_1k"] for r in records if r["semicolons_per_1k"] is not None]
        ),
        "paper_level_emdashes_per_1k": _quantiles_summary(
            [r["emdashes_per_1k"] for r in records if r["emdashes_per_1k"] is not None]
        ),
        "paper_level_mean_sentence_words": _quantiles_summary(
            [r["mean_sentence_words"] for r in records if r["mean_sentence_words"] is not None]
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Compute descriptive style statistics over a local folder of .tex papers.")
    parser.add_argument("--corpus-dir", required=True, help="Directory containing LaTeX manuscripts")
    parser.add_argument("--output", help="Optional output JSON path")
    args = parser.parse_args()

    corpus_root = pathlib.Path(args.corpus_dir)
    prof_name, prof = get_profile("stats-journal")
    mains = _discover_main_tex_files(corpus_root)
    if not mains:
        sys.exit(f"No main .tex files with \\begin{{document}} found under {corpus_root}")

    records = []
    for idx, main_tex in enumerate(mains, start=1):
        docs, _ = lex_file(main_tex, follow_inputs=True)
        rep = analyze_documents(docs, prof_name, prof)
        m = rep["metrics"]
        if m["prose_words"] < 300:
            continue
        records.append(
            {
                "paper_index": idx,
                "prose_words": m["prose_words"],
                "sentences": m["sentences"],
                "mean_sentence_words": m["mean_sentence_words"],
                "headings_total": m["headings"]["total"],
                "subsubsections": m["headings"]["subsubsection"],
                "paragraphs": m["headings"]["paragraph"],
                "words_per_heading": m["words_per_heading"],
                "semicolons": m["semicolons"],
                "semicolons_per_1k": m["semicolons_per_1k"],
                "emdashes": m["emdashes"],
                "emdashes_per_1k": m["emdashes_per_1k"],
            }
        )

    payload = {
        "schema_version": "1.0",
        "extractor_version": f"aw_lint {__version__}",
        "overall": summarize_records(records),
    }
    if args.output:
        pathlib.Path(args.output).write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
