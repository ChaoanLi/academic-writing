"""Evidence-preservation comparison engine (--compare mode).

Compares citation multisets, label multisets (including duplicate labels),
cross-reference multisets, normalized mathematical expression multisets,
numeric literal multisets, theorem-family environment counts, input order,
and verbatim protected text slices.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field

from .lexer import LexedDocument


@dataclass
class InventoryDiff:
    name: str
    removed: dict[str, int]
    added: dict[str, int]

    @property
    def changed(self) -> bool:
        return bool(self.removed or self.added)


@dataclass
class EvidenceComparison:
    diffs: list[InventoryDiff] = field(default_factory=list)
    protected_modified: bool = False
    input_order_changed: bool = False
    format_mismatch: bool = False
    unresolved_before: list[str] = field(default_factory=list)
    unresolved_after: list[str] = field(default_factory=list)

    @property
    def has_integrity_changes(self) -> bool:
        return (
            self.format_mismatch
            or self.protected_modified
            or self.input_order_changed
            or bool(self.unresolved_before or self.unresolved_after)
            or any(d.changed for d in self.diffs)
        )


def _merge_counter(docs: list[LexedDocument], attr: str) -> Counter:
    total: Counter = Counter()
    for d in docs:
        total.update(getattr(d, attr))
    return total


def _diff_counter(name: str, before: Counter, after: Counter) -> InventoryDiff:
    return InventoryDiff(
        name=name,
        removed=dict(sorted((before - after).items())),
        added=dict(sorted((after - before).items())),
    )


def compare_documents(
    before_docs: list[LexedDocument],
    after_docs: list[LexedDocument],
    unresolved_before: list[str] | None = None,
    unresolved_after: list[str] | None = None,
) -> EvidenceComparison:
    res = EvidenceComparison(
        unresolved_before=list(unresolved_before or []),
        unresolved_after=list(unresolved_after or []),
    )
    if not before_docs or not after_docs:
        return res

    if before_docs[0].is_tex != after_docs[0].is_tex:
        res.format_mismatch = True

    checks = [
        ("citations", "cite_counts"),
        ("labels", "label_counts"),
        ("cross_references", "ref_counts"),
        ("math_expressions", "math_counts"),
        ("numeric_literals", "number_counts"),
        ("theorem_environments", "env_counts"),
        ("macro_definitions", "macro_defs"),
    ]
    for label, attr in checks:
        b_cnt = _merge_counter(before_docs, attr)
        a_cnt = _merge_counter(after_docs, attr)
        res.diffs.append(_diff_counter(label, b_cnt, a_cnt))

    b_prot = [s for d in before_docs for s in d.protected_slices]
    a_prot = [s for d in after_docs for s in d.protected_slices]
    if b_prot != a_prot:
        res.protected_modified = True

    b_inputs = [t for d in before_docs for t, _ in d.input_targets]
    a_inputs = [t for d in after_docs for t, _ in d.input_targets]
    if b_inputs != a_inputs:
        res.input_order_changed = True

    return res
