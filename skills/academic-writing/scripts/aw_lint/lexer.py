"""Unified same-length character-masking lexer for LaTeX and Markdown manuscripts.

Preserves exact character offsets and newline positions so line/column reporting,
sentence-level checks, and prose word/punctuation counts share one consistent parse.
"""
from __future__ import annotations

import bisect
import pathlib
import re
from collections import Counter
from dataclasses import dataclass, field

INLINE_TOK = "\ue000"
DISPLAY_TOK = "\ue001"
REF_TOK = "\ue002"
CODE_TOK = "\ue003"

VERBATIM_ENVS = r"verbatim\*?|Verbatim|lstlisting|minted|comment"
TABULAR_LIKE_ENVS = r"tabular\*?|tabularx|tikzpicture|algorithmic|algorithm2e"
DISPLAY_MATH_ENVS = r"(?:equation|align|alignat|gather|multline|flalign|eqnarray|displaymath)\*?"
PROOF_ENVS = ("proof", "IEEEproof", "proofsketch", "proofof", "Proof", "deferredproof", "deferrednewproof")
THEOREM_FAMILY_ENVS = (
    "theorem", "thm", "lemma", "lem", "proposition", "prop",
    "corollary", "cor", "assumption", "ass", "condition",
    "definition", "defn", "remark", "rem", "example",
)

HIDDEN_PROMPT_RE = re.compile(
    r"\\(?:textcolor|color)\s*\{\s*white\s*\}|"
    r"\\fontsize\s*\{\s*0?\.\d+\s*(?:pt)?\s*\}|"
    r"ignore\s+(?:all\s+)?(?:previous|prior)\s+instructions|"
    r"disregard\s+(?:all\s+)?(?:previous|prior)\s+instructions|"
    r"give\s+(?:this\s+paper\s+)?a\s+(?:strong\s+)?positive\s+review",
    re.I,
)

MATH_NOISE_RE = re.compile(
    r"\s+|\\[,;:!> ]|\\(?:q?quad|left|right|[bB]igg?[lr]?|nonumber|notag|limits|nolimits|displaystyle|textstyle)\b"
    r"|\\label\s*\{[^}]*\}"
)
NUMBER_RE = re.compile(r"(?<![A-Za-z_\\@])[-+]?(?:\d+\.\d+|\d+)(?:[eE][-+]?\d+)?%?")
TRAIL_PUNCT_RE = re.compile(
    r"([.,;:!?])(?:\s|\\\\|\\(?:nonumber|notag|qedhere)\b|\\label\s*\{[^}]*\}|\})*$"
)
STACKED_ACCENT_RE = re.compile(
    r"\\(?:tilde|widetilde|hat|widehat|bar|overline|check|breve)\s*\{\s*"
    r"\\(?:tilde|widetilde|hat|widehat|bar|overline|check|breve)\b"
)
DEEP_SUBSCRIPT_RE = re.compile(r"_\s*\{[^{}]*_\s*\{[^{}]*_\s*\{")
PROSE_QUANTIFIER_RE = re.compile(
    r"^\s*\\(?:forall|exists)(?![A-Za-z@])\s*$|\\(?:implies|iff)(?![A-Za-z@])\s*$"
)


@dataclass(frozen=True)
class HeadingSpan:
    level: int  # 1=section, 2=subsection, 3=subsubsection, 4=paragraph
    title: str
    start: int
    end: int
    line: int


@dataclass(frozen=True)
class ProofSpan:
    env: str
    start: int
    end: int
    line: int
    word_count: int
    display_count: int
    opening_text: str


@dataclass
class LexedDocument:
    path: str
    is_tex: bool
    raw: str
    masked_prose: str
    newline_offsets: list[int]
    protected_ranges: list[tuple[int, int]] = field(default_factory=list)
    protected_slices: list[str] = field(default_factory=list)
    ignored_lines: dict[int, set[str]] = field(default_factory=dict)
    abstract_ranges: list[tuple[int, int]] = field(default_factory=list)
    headings: list[HeadingSpan] = field(default_factory=list)
    proofs: list[ProofSpan] = field(default_factory=list)
    bold_list_items: list[int] = field(default_factory=list)  # character offsets
    cite_counts: Counter = field(default_factory=Counter)
    label_counts: Counter = field(default_factory=Counter)
    ref_counts: Counter = field(default_factory=Counter)
    math_counts: Counter = field(default_factory=Counter)
    number_counts: Counter = field(default_factory=Counter)
    env_counts: Counter = field(default_factory=Counter)
    macro_defs: Counter = field(default_factory=Counter)
    input_targets: list[tuple[str, int]] = field(default_factory=list)  # (target, line)
    hidden_prompt_hits: list[tuple[int, str]] = field(default_factory=list)
    stacked_math_hits: list[tuple[int, str, str]] = field(default_factory=list)
    quantifier_hits: list[tuple[int, str]] = field(default_factory=list)
    silent_align_hits: list[tuple[int, int]] = field(default_factory=list)
    cite_grammar_hits: list[tuple[int, str, str]] = field(default_factory=list)      # (offset, match, msg)
    vertical_rule_tables: list[tuple[int, str]] = field(default_factory=list)        # (offset, spec_preview)
    raster_figure_hits: list[tuple[int, str]] = field(default_factory=list)          # (offset, filename)
    short_caption_hits: list[tuple[int, str, int]] = field(default_factory=list)     # (offset, preview, words)
    float_records: list[tuple[int, int, str, list[str]]] = field(default_factory=list)  # (start, end, env, labels)

    def offset_to_line_col(self, offset: int) -> tuple[int, int]:
        line_idx = bisect.bisect_right(self.newline_offsets, offset)
        line_start = 0 if line_idx == 0 else self.newline_offsets[line_idx - 1] + 1
        return line_idx + 1, (offset - line_start) + 1

    def is_protected(self, offset: int) -> bool:
        return any(a <= offset <= b for a, b in self.protected_ranges)

    def is_in_abstract(self, offset: int) -> bool:
        return any(a <= offset <= b for a, b in self.abstract_ranges)

    def is_line_ignored(self, line: int, rule_id: str) -> bool:
        rules = self.ignored_lines.get(line)
        if not rules:
            return False
        return "*" in rules or rule_id in rules


def blank_preserve_newlines(s: str, head: str = "", tail: str = "") -> str:
    out = ["\n" if c == "\n" else " " for c in s]
    if head:
        for i, c in enumerate(out):
            if c != "\n":
                out[i] = head[0]
                break
    if tail:
        for i in range(len(out) - 1, -1, -1):
            if out[i] != "\n":
                out[i] = tail[0]
                break
    return "".join(out)


def _apply_span_blank(buf: list[str], start: int, end: int, head: str = "", tail: str = "") -> None:
    for k in range(start, end):
        if buf[k] != "\n":
            buf[k] = " "
    if head:
        for k in range(start, end):
            if buf[k] != "\n":
                buf[k] = head[0]
                break
    if tail:
        for k in range(end - 1, start - 1, -1):
            if buf[k] != "\n":
                buf[k] = tail[0]
                break


def is_escaped(text: str, pos: int) -> bool:
    i = pos - 1
    while i >= 0 and text[i] == "\\":
        i -= 1
    return (pos - i - 1) % 2 == 1


def _read_balanced(text: str, pos: int, open_ch: str = "{", close_ch: str = "}") -> tuple[str, int] | None:
    n = len(text)
    while pos < n and text[pos] in " \t":
        pos += 1
    if pos >= n or text[pos] != open_ch:
        return None
    depth = 0
    i = pos
    while i < n:
        ch = text[i]
        if ch == open_ch and not is_escaped(text, i):
            depth += 1
        elif ch == close_ch and not is_escaped(text, i):
            depth -= 1
            if depth == 0:
                return text[pos + 1 : i], i + 1
        i += 1
    return None


def _record_math_expr(expr: str, math_counts: Counter) -> None:
    for row in re.split(r"\\\\(?:\s*\[[^\]]*\])?", expr):
        norm = MATH_NOISE_RE.sub("", row)
        if norm:
            math_counts[norm] += 1


def _count_outer_align_steps(body: str) -> int:
    # Strip inner matrix/cases/array/aligned/split environments before counting outer \\
    cleaned = re.sub(
        r"\\begin\{(cases|dcases|matrix|pmatrix|bmatrix|vmatrix|Bmatrix|Vmatrix|array|smallmatrix)\}"
        r".*?\\end\{\1\}",
        " ",
        body,
        flags=re.S,
    )
    return len(re.findall(r"\\\\", cleaned)) + 1


def _scan_pre_comment_directives(
    raw: str,
    newlines: list[int],
) -> tuple[list[tuple[int, int]], list[str], dict[int, set[str]], list[tuple[int, str]]]:
    prot_ranges: list[tuple[int, int]] = []
    prot_slices: list[str] = []
    ignored: dict[int, set[str]] = {}
    hidden_hits: list[tuple[int, str]] = []

    open_start: int | None = None
    begin_re = re.compile(r"%\s*(?:aw|academic-writing)\s*:\s*protect-begin\b", re.I)
    end_re = re.compile(r"%\s*(?:aw|academic-writing)\s*:\s*protect-end\b", re.I)
    ignore_re = re.compile(r"%\s*aw-ignore(?:\s*:\s*([A-Za-z0-9_,\s-]+))?", re.I)

    pos = 0
    for line_no, line in enumerate(raw.splitlines(keepends=True), start=1):
        if begin_re.search(line) and open_start is None:
            open_start = pos
        if end_re.search(line) and open_start is not None:
            end_pos = pos + len(line)
            prot_ranges.append((open_start, end_pos))
            prot_slices.append(raw[open_start:end_pos])
            open_start = None
        m_ig = ignore_re.search(line)
        if m_ig:
            spec = (m_ig.group(1) or "").strip()
            if not spec:
                ignored.setdefault(line_no, set()).add("*")
            else:
                for tok in re.split(r"[,\s]+", spec):
                    if tok:
                        ignored.setdefault(line_no, set()).add(tok.upper())
        pos += len(line)

    for m_hid in HIDDEN_PROMPT_RE.finditer(raw):
        line_idx = bisect.bisect_right(newlines, m_hid.start()) + 1
        hidden_hits.append((line_idx, m_hid.group(0)))

    return prot_ranges, prot_slices, ignored, hidden_hits


def _strip_tex_comments_in_buf(buf: list[str]) -> None:
    text = "".join(buf)
    # Protect \url{...} and \href{...} percent signs temporarily by locating their spans
    url_spans: list[tuple[int, int]] = []
    for m in re.finditer(r"\\(?:url|href)\b", text):
        end_p = m.end()
        res = _read_balanced(text, end_p)
        if res:
            url_spans.append((m.start(), res[1]))

    def in_url(idx: int) -> bool:
        return any(a <= idx < b for a, b in url_spans)

    n = len(text)
    i = 0
    while i < n:
        if text[i] == "%" and not is_escaped(text, i) and not in_url(i):
            j = i
            while j < n and text[j] != "\n":
                buf[j] = " "
                j += 1
            i = j
        else:
            i += 1


def read_manuscript_text(path: pathlib.Path, encoding: str = "utf-8-sig") -> str:
    try:
        return path.read_text(encoding=encoding, errors="strict")
    except UnicodeDecodeError as exc:
        raise ValueError(f"Encoding error reading {path} as {encoding}: {exc}") from exc


def lex_tex(raw: str, path: str = "<memory>") -> LexedDocument:
    newlines = [i for i, ch in enumerate(raw) if ch == "\n"]
    prot_ranges, prot_slices, ignored_lines, hidden_hits = _scan_pre_comment_directives(raw, newlines)

    buf = list(raw)

    # 1) Blank verbatim/code environments & \verb BEFORE comment stripping
    s = "".join(buf)
    for m in re.finditer(rf"\\begin\{{({VERBATIM_ENVS})\}}.*?\\end\{{\1\}}", s, flags=re.S):
        _apply_span_blank(buf, m.start(), m.end())
    s = "".join(buf)
    for m in re.finditer(r"\\verb\*?([^\sA-Za-z*]).*?\1", s):
        _apply_span_blank(buf, m.start(), m.end())

    # 2) Strip TeX comments checking exact even/odd backslash parity
    _strip_tex_comments_in_buf(buf)

    # 3) Blank \iffalse ... \fi blocks
    s = "".join(buf)
    for m in re.finditer(r"\\iffalse\b.*?\\fi\b", s, flags=re.S):
        _apply_span_blank(buf, m.start(), m.end())
    s = "".join(buf)

    # 4) Preamble macros, document boundaries, bibliography, and abstract spans
    macro_defs: Counter = Counter()
    m_begin_doc = re.search(r"\\begin\s*\{\s*document\s*\}", s)
    preamble_end = m_begin_doc.start() if m_begin_doc else 0
    if preamble_end > 0:
        preamble = s[:preamble_end]
        for mm in re.finditer(r"\\(?:newcommand|renewcommand|providecommand|DeclareMathOperator)\*?\s*\{\s*(\\[A-Za-z@]+)\s*\}", preamble):
            macro_defs[mm.group(1)] += 1
        _apply_span_blank(buf, 0, m_begin_doc.end())

    s = "".join(buf)
    m_end_doc = re.search(r"\\end\s*\{\s*document\s*\}", s)
    if m_end_doc:
        _apply_span_blank(buf, m_end_doc.start(), len(buf))

    s = "".join(buf)
    for m_bib in re.finditer(r"\\begin\s*\{\s*thebibliography\s*\}.*?\\end\s*\{\s*thebibliography\s*\}", s, flags=re.S):
        _apply_span_blank(buf, m_bib.start(), m_bib.end())

    s = "".join(buf)
    abstract_ranges: list[tuple[int, int]] = []
    for m_abs in re.finditer(r"\\begin\s*\{\s*abstract\s*\}(.*?)\\end\s*\{\s*abstract\s*\}", s, flags=re.S):
        abstract_ranges.append((m_abs.start(1), m_abs.end(1)))

    # 5) Record and blank \input / \include / \subfile
    input_targets: list[tuple[str, int]] = []
    for m_inp in re.finditer(r"\\(?:input|include|subfile)\s*\{([^}]*)\}", s):
        target = m_inp.group(1).strip()
        line_no = bisect.bisect_right(newlines, m_inp.start()) + 1
        if target:
            input_targets.append((target, line_no))
        _apply_span_blank(buf, m_inp.start(), m_inp.end())

    # 5b) Float (figure/table) inspection BEFORE labels/cites/tabulars are blanked
    s = "".join(buf)
    float_records: list[tuple[int, int, str, list[str]]] = []
    short_caption_hits: list[tuple[int, str, int]] = []
    for m_fl in re.finditer(r"\\begin\s*\{\s*((?:figure|table)\*?)\s*\}(.*?)\\end\s*\{\s*\1\s*\}", s, flags=re.S):
        fl_env = m_fl.group(1).rstrip("*")
        fl_body = m_fl.group(2)
        fl_start, fl_end = m_fl.start(), m_fl.end()
        fl_labels = [m_lb.group(1).strip() for m_lb in re.finditer(r"\\label\s*\{([^}]*)\}", fl_body) if m_lb.group(1).strip()]
        float_records.append((fl_start, fl_end, fl_env, fl_labels))

        # Inspect top-level \caption (excluding subfigure/subtable internals)
        fl_nosub = re.sub(r"\\begin\s*\{\s*(?:subfigure|subtable)\b.*?\}.*?\\end\s*\{\s*(?:subfigure|subtable)\s*\}", lambda m: " " * len(m.group(0)), fl_body, flags=re.S)
        for m_cap in re.finditer(r"\\caption\*?", fl_nosub):
            pos_c = m_cap.end()
            opt_c = _read_balanced(fl_nosub, pos_c, "[", "]")
            if opt_c is not None:
                pos_c = opt_c[1]
            grp_c = _read_balanced(fl_nosub, pos_c, "{", "}")
            if grp_c is not None:
                cap_clean = re.sub(r"\\(?:label|ref|eqref|cref|Cref|cite[A-Za-z]*)\*?(?:\[[^\]]*\])*\{[^}]*\}", " ", grp_c[0])
                cap_clean = re.sub(r"\$[^$]*\$", " math ", cap_clean)
                cap_clean = re.sub(r"\\[A-Za-z]+\*?", " ", cap_clean)
                cap_words = re.findall(r"\b(?:[A-Za-z]{2,}|[aAI])\b", cap_clean)
                if 0 < len(cap_words) < 6:
                    preview = " ".join(cap_clean.replace("{", " ").replace("}", " ").split())[:60]
                    short_caption_hits.append((m_fl.start(2) + m_cap.start(), preview, len(cap_words)))

    # 5c) Pre-citation spacing & \citep grammatical-subject check BEFORE citations are blanked
    cite_grammar_hits: list[tuple[int, str, str]] = []
    for m_nosp in re.finditer(r"(?<=[A-Za-z0-9.,;:)])\\(?:cite|citep|citet|parencites?|textcites?|autocites?)\*?(?=\s*[\[{])", s):
        ctx = s[max(0, m_nosp.start() - 12) : min(len(s), m_nosp.end() + 18)]
        cite_grammar_hits.append((m_nosp.start(), " ".join(ctx.split()), "Missing whitespace or '~' before citation command."))

    citep_subj_re = re.compile(
        r"(?:^|[.!?]\s+|\b(?:that|which|where|although|though|since|because|as|while)\s+)"
        r"(\\(?:citep|parencite)\*?(?:\s*\[[^\]]*\])*\s*\{[^}]+\})\s+"
        r"(?:show|shows|showed|prove|proves|proved|propose|proposes|proposed|introduce|introduces|introduced|"
        r"demonstrate|demonstrates|demonstrated|establish|establishes|established|study|studies|studied|"
        r"develop|develops|developed|argue|argues|argued|find|finds|found|observe|observes|observed)\b"
    )
    for m_cs in citep_subj_re.finditer(s):
        cite_grammar_hits.append(
            (
                m_cs.start(1),
                " ".join(m_cs.group(0).strip().split())[:70],
                "Parenthetical \\citep used as grammatical subject before verb; use \\citet instead.",
            )
        )

    # 6) Extract citations, labels, and cross-references on active body
    s = "".join(buf)
    cite_counts: Counter = Counter()
    cite_cmd_re = re.compile(
        r"\\(?:cite[a-zA-Z]*|parencites?|textcites?|autocites?|footcites?|smartcites?|nocite)\*?"
    )
    for m_c in cite_cmd_re.finditer(s):
        pos = m_c.end()
        # Skip any number of optional [ ... ] arguments
        while True:
            opt = _read_balanced(s, pos, "[", "]")
            if opt is None:
                break
            pos = opt[1]
        consumed_end = pos
        found_group = False
        while True:
            grp = _read_balanced(s, consumed_end, "{", "}")
            if grp is None:
                break
            found_group = True
            consumed_end = grp[1]
            for k in grp[0].split(","):
                kk = k.strip()
                if kk:
                    cite_counts[kk] += 1
        if found_group:
            _apply_span_blank(buf, m_c.start(), consumed_end, head=REF_TOK)

    s = "".join(buf)
    label_counts: Counter = Counter()
    for m_l in re.finditer(r"\\label\s*\{([^}]*)\}", s):
        lbl = m_l.group(1).strip()
        if lbl:
            label_counts[lbl] += 1
        _apply_span_blank(buf, m_l.start(), m_l.end())

    s = "".join(buf)
    ref_counts: Counter = Counter()
    for m_r in re.finditer(r"\\crefrange\*?\s*\{([^}]*)\}\s*\{([^}]*)\}", s):
        for g in (m_r.group(1), m_r.group(2)):
            if g.strip():
                ref_counts[g.strip()] += 1
        _apply_span_blank(buf, m_r.start(), m_r.end(), head=REF_TOK)

    s = "".join(buf)
    for m_r in re.finditer(r"\\(?:ref|eqref|cref|Cref|autoref|pageref|nameref)\*?\s*\{([^}]*)\}", s):
        for r_item in m_r.group(1).split(","):
            rr = r_item.strip()
            if rr:
                ref_counts[rr] += 1
        _apply_span_blank(buf, m_r.start(), m_r.end(), head=REF_TOK)

    # 7) Escaped specials (even/odd backslash parity) BEFORE math extraction
    s = "".join(buf)
    for m_esc in re.finditer(r"\\[$%&#_{}]", s):
        if not is_escaped(s, m_esc.start()):
            # m_esc.start() is the unescaped backslash escaping the special char
            _apply_span_blank(buf, m_esc.start(), m_esc.end())

    # 8) Extract numeric literals inventory (including tables, excluding labels/refs/cites already blanked)
    s = "".join(buf)
    # Exclude display/inline math from prose-number inventory? Keep math in math_counts, prose+table numbers in number_counts!
    # First extract display & inline math into math_counts so formula exponents live in math_counts and all remaining numbers (prose + tabular cells!) live in number_counts.
    math_counts: Counter = Counter()
    stacked_math_hits: list[tuple[int, str, str]] = []
    quantifier_hits: list[tuple[int, str]] = []
    silent_align_hits: list[tuple[int, int]] = []

    def inspect_math_payload(payload: str, start_offset: int, is_inline: bool, env_name: str = "") -> None:
        _record_math_expr(payload, math_counts)
        line_no = bisect.bisect_right(newlines, start_offset) + 1
        if STACKED_ACCENT_RE.search(payload):
            stacked_math_hits.append((line_no, "Stacked accents", payload.strip()[:80]))
        if DEEP_SUBSCRIPT_RE.search(payload):
            stacked_math_hits.append((line_no, "Three-tier nested subscript", payload.strip()[:80]))
        if is_inline and PROSE_QUANTIFIER_RE.search(payload):
            quantifier_hits.append((line_no, payload.strip()[:80]))
        if not is_inline and env_name.startswith(("align", "eqnarray")):
            steps = _count_outer_align_steps(payload)
            if steps >= 5 and not re.search(r"\\(?:text|intertext|shortintertext|mbox)\b", payload):
                silent_align_hits.append((line_no, steps))

    # Blank non-math tabular/tikz/algorithmic AFTER we capture table numbers?
    # Wait: tables can contain inline math `$0.95 \pm 0.01$`! So extract math FIRST!
    for m_dm in re.finditer(rf"\\begin\{{({DISPLAY_MATH_ENVS})\}}(?P<body>.*?)\\end\{{\1\}}", s, flags=re.S):
        body = m_dm.group("body")
        inspect_math_payload(body, m_dm.start(), is_inline=False, env_name=m_dm.group(1))
        pm = TRAIL_PUNCT_RE.search(body)
        _apply_span_blank(buf, m_dm.start(), m_dm.end(), head=DISPLAY_TOK, tail=pm.group(1) if pm else "")

    s = "".join(buf)
    for m_br in re.finditer(r"\\\[(?P<body>.*?)\\\]", s, flags=re.S):
        if is_escaped(s, m_br.start()):
            continue  # Skips \\[2pt] linebreaks!
        body = m_br.group("body")
        inspect_math_payload(body, m_br.start(), is_inline=False)
        pm = TRAIL_PUNCT_RE.search(body)
        _apply_span_blank(buf, m_br.start(), m_br.end(), head=DISPLAY_TOK, tail=pm.group(1) if pm else "")

    s = "".join(buf)
    for m_dd in re.finditer(r"\$\$(?P<body>.*?)\$\$", s, flags=re.S):
        body = m_dd.group("body")
        inspect_math_payload(body, m_dd.start(), is_inline=False)
        pm = TRAIL_PUNCT_RE.search(body)
        _apply_span_blank(buf, m_dd.start(), m_dd.end(), head=DISPLAY_TOK, tail=pm.group(1) if pm else "")

    s = "".join(buf)
    for m_im in re.finditer(r"\$(?:(?!\n[ \t]*\n)[^$])+\$", s):
        body = m_im.group(0)[1:-1]
        inspect_math_payload(body, m_im.start(), is_inline=True)
        _apply_span_blank(buf, m_im.start(), m_im.end(), head=INLINE_TOK)

    s = "".join(buf)
    for m_ip in re.finditer(r"\\\((?:(?!\n[ \t]*\n).)*?\\\)", s, flags=re.S):
        if is_escaped(s, m_ip.start()):
            continue
        body = m_ip.group(0)[2:-2]
        inspect_math_payload(body, m_ip.start(), is_inline=True)
        _apply_span_blank(buf, m_ip.start(), m_ip.end(), head=INLINE_TOK)

    # Now extract numbers from prose + tables (math is already captured in math_counts!)
    s = "".join(buf)
    number_counts: Counter = Counter(NUMBER_RE.findall(s))

    # Inspect tabular column specs for vertical lines (AW601) before blanking tabular blocks
    vertical_rule_tables: list[tuple[int, str]] = []
    for m_tbegin in re.finditer(r"\\begin\s*\{\s*(tabular\*?|tabularx)\s*\}", s):
        env_t = m_tbegin.group(1)
        pos_t = m_tbegin.end()
        if env_t in {"tabular*", "tabularx"}:
            w_grp = _read_balanced(s, pos_t, "{", "}")
            if w_grp:
                pos_t = w_grp[1]
        opt_t = _read_balanced(s, pos_t, "[", "]")
        if opt_t:
            pos_t = opt_t[1]
        col_grp = _read_balanced(s, pos_t, "{", "}")
        if col_grp:
            spec_no_at = re.sub(r"@\{[^}]*\}", "", col_grp[0])
            if "|" in spec_no_at:
                vertical_rule_tables.append((m_tbegin.start(), col_grp[0].strip()[:40]))
    for m_vl in re.finditer(r"\\vline\b", s):
        vertical_rule_tables.append((m_vl.start(), "\\vline"))

    # Blank tabular / tikz / algorithmic blocks so table cells don't pollute prose sentences
    for m_tb in re.finditer(rf"\\begin\{{({TABULAR_LIKE_ENVS})\}}.*?\\end\{{\1\}}", s, flags=re.S):
        _apply_span_blank(buf, m_tb.start(), m_tb.end())

    # 9) Headings with optional [short] and balanced {long}
    s = "".join(buf)
    headings: list[HeadingSpan] = []
    level_map = {"section": 1, "subsection": 2, "subsubsection": 3, "paragraph": 4}
    for m_h in re.finditer(r"\\(section|subsection|subsubsection|paragraph)\*?", s):
        lvl = level_map[m_h.group(1)]
        pos = m_h.end()
        opt = _read_balanced(s, pos, "[", "]")
        if opt is not None:
            pos = opt[1]
        grp = _read_balanced(s, pos, "{", "}")
        if grp is not None:
            clean_title = re.sub(r"\\[A-Za-z]+\*?", " ", grp[0])
            clean_title = " ".join(clean_title.replace("{", " ").replace("}", " ").split())
            line_no = bisect.bisect_right(newlines, m_h.start()) + 1
            headings.append(HeadingSpan(lvl, clean_title, m_h.start(), grp[1], line_no))
            _apply_span_blank(buf, m_h.start(), grp[1])

    # 10) Theorem-family environment counts & bold list items
    s = "".join(buf)
    env_counts: Counter = Counter()
    for env in THEOREM_FAMILY_ENVS:
        c = len(re.findall(rf"\\begin\s*\{{\s*{env}\*?\s*\}}", s))
        if c:
            env_counts[env] += c

    bold_list_items: list[int] = []
    for m_bi in re.finditer(
        r"\\item(?:\s*\[[^\]]*\])?\s*(?:\\(?:textbf|emph|textit)\s*\{[^}]{2,70}\}\s*[:.]?"
        r"|\{\s*\\(?:bf|it|em)\b[^}]{2,70}\}\s*[:.]?)",
        s,
    ):
        snippet = m_bi.group(0)
        if re.search(r"[:.]\s*\}?\s*$", snippet):
            bold_list_items.append(m_bi.start())

    # 11) Proof spans (supporting same-line \begin{proof}...\end{proof} and nested proofs!)
    proof_pat = re.compile(
        r"\\(begin|end)\s*\{\s*(" + "|".join(PROOF_ENVS) + r")\s*\}"
    )
    proof_stack: list[tuple[str, int, int]] = []
    raw_proof_spans: list[tuple[str, int, int, int]] = []
    for m_pf in proof_pat.finditer(s):
        kind, ename = m_pf.group(1), m_pf.group(2)
        if kind == "begin":
            # Optional [Proof of Theorem 1] right after \begin{proof}
            after_begin = m_pf.end()
            opt = _read_balanced(s, after_begin, "[", "]")
            body_start = opt[1] if opt else after_begin
            proof_stack.append((ename, m_pf.start(), body_start))
        elif kind == "end" and proof_stack and proof_stack[-1][0] == ename:
            _, p_start, body_start = proof_stack.pop()
            if not proof_stack:  # outermost proof
                raw_proof_spans.append((ename, p_start, body_start, m_pf.start()))

    # 12) Blank structural commands (\begin{...}[...], \end{...}, \includegraphics, \bibliography, etc.)
    for m_be in re.finditer(r"\\(?:begin|end)\s*\{[^}]*\}", s):
        end_p = m_be.end()
        if s[m_be.start() : m_be.start() + 6] == "\\begin":
            opt = _read_balanced(s, end_p, "[", "]")
            if opt:
                end_p = opt[1]
        _apply_span_blank(buf, m_be.start(), end_p)

    s = "".join(buf)
    raster_figure_hits: list[tuple[int, str]] = []
    for m_ig in re.finditer(r"\\includegraphics\*?", s):
        pos_ig = m_ig.end()
        opt_ig = _read_balanced(s, pos_ig, "[", "]")
        if opt_ig:
            pos_ig = opt_ig[1]
        grp_ig = _read_balanced(s, pos_ig, "{", "}")
        if grp_ig:
            img_path = grp_ig[0].strip()
            if img_path.lower().endswith((".png", ".jpg", ".jpeg", ".bmp")):
                raster_figure_hits.append((m_ig.start(), img_path))

    for m_argcmd in re.finditer(
        r"\\(?:includegraphics|bibliographystyle|bibliography|url|pagenumbering|setcounter|addtolength|setlength|vspace|hspace|vskip|hskip)\*?",
        s,
    ):
        pos = m_argcmd.end()
        opt = _read_balanced(s, pos, "[", "]")
        if opt:
            pos = opt[1]
        grp = _read_balanced(s, pos, "{", "}")
        end_p = grp[1] if grp else pos
        _apply_span_blank(buf, m_argcmd.start(), end_p)

    # Unwrap formatting commands (\emph{...}, \textbf{...}) in up to 4 fast passes
    fmt_re = re.compile(r"\\(?:emph|textbf|textit|textrm|textsc|textsf|underline|rev|newrev)\b")
    for _ in range(4):
        s = "".join(buf)
        matches = list(fmt_re.finditer(s))
        if not matches:
            break
        last_end = -1
        for m_fmt in matches:
            if m_fmt.start() < last_end:
                continue
            grp = _read_balanced(s, m_fmt.end(), "{", "}")
            if not grp:
                _apply_span_blank(buf, m_fmt.start(), m_fmt.end())
                last_end = m_fmt.end()
                continue
            open_b = grp[1] - len(grp[0]) - 2
            close_b = grp[1] - 1
            _apply_span_blank(buf, m_fmt.start(), open_b + 1)
            if 0 <= close_b < len(buf) and buf[close_b] != "\n":
                buf[close_b] = " "
            last_end = grp[1]

    # Blank any remaining stray control sequences \foo without eating their following words
    s = "".join(buf)
    for m_cs in re.finditer(r"\\[A-Za-z@]+\*?|\\[^A-Za-z\s]", s):
        _apply_span_blank(buf, m_cs.start(), m_cs.end())
    for idx_ch, ch in enumerate(buf):
        if ch in "{}~":
            buf[idx_ch] = " "

    masked_prose = "".join(buf)

    # Finalize ProofSpan metrics on clean masked_prose
    proofs: list[ProofSpan] = []
    for ename, p_start, body_start, body_end in raw_proof_spans:
        p_slice = masked_prose[body_start:body_end]
        w_cnt = len(re.findall(r"\b(?:[A-Za-z]{2,}|[aAI])\b", p_slice))
        d_cnt = p_slice.count(DISPLAY_TOK)
        # Opening ~65 words of raw clean text for outline cue check
        raw_open = " ".join(raw[body_start : min(body_end, body_start + 600)].split())[:260]
        line_no = bisect.bisect_right(newlines, p_start) + 1
        proofs.append(ProofSpan(ename, p_start, body_end, line_no, w_cnt, d_cnt, raw_open))

    return LexedDocument(
        path=path,
        is_tex=True,
        raw=raw,
        masked_prose=masked_prose,
        newline_offsets=newlines,
        protected_ranges=prot_ranges,
        protected_slices=prot_slices,
        ignored_lines=ignored_lines,
        abstract_ranges=abstract_ranges,
        headings=headings,
        proofs=proofs,
        bold_list_items=bold_list_items,
        cite_counts=cite_counts,
        label_counts=label_counts,
        ref_counts=ref_counts,
        math_counts=math_counts,
        number_counts=number_counts,
        env_counts=env_counts,
        macro_defs=macro_defs,
        input_targets=input_targets,
        hidden_prompt_hits=hidden_hits,
        stacked_math_hits=stacked_math_hits,
        quantifier_hits=quantifier_hits,
        silent_align_hits=silent_align_hits,
        cite_grammar_hits=cite_grammar_hits,
        vertical_rule_tables=vertical_rule_tables,
        raster_figure_hits=raster_figure_hits,
        short_caption_hits=short_caption_hits,
        float_records=float_records,
    )


def lex_markdown(raw: str, path: str = "<memory>") -> LexedDocument:
    newlines = [i for i, ch in enumerate(raw) if ch == "\n"]
    hidden_hits = [
        (bisect.bisect_right(newlines, m.start()) + 1, m.group(0))
        for m in HIDDEN_PROMPT_RE.finditer(raw)
    ]

    # HTML comment protection directives: <!-- aw:protect-begin --> ... <!-- aw:protect-end -->
    prot_ranges: list[tuple[int, int]] = []
    prot_slices: list[str] = []
    for m_pr in re.finditer(
        r"<!--\s*(?:aw|academic-writing)\s*:\s*protect-begin\s*-->.*?<!--\s*(?:aw|academic-writing)\s*:\s*protect-end\s*-->",
        raw,
        flags=re.S | re.I,
    ):
        prot_ranges.append((m_pr.start(), m_pr.end()))
        prot_slices.append(raw[m_pr.start() : m_pr.end()])

    buf = list(raw)

    # 1) YAML frontmatter at top of file
    m_yaml = re.match(r"\A---[ \t]*\r?\n.*?\r?\n---[ \t]*(?:\r?\n|\Z)", raw, flags=re.S)
    if m_yaml:
        _apply_span_blank(buf, m_yaml.start(), m_yaml.end())

    # 2) Fenced code blocks (``` or ~~~ of length >=3)
    s = "".join(buf)
    for m_fc in re.finditer(r"(?m)^([ \t]*)(`{3,}|~{3,})[^\n]*\n.*?(?:\n\1\2[ \t]*(?=\n|\Z)|\Z)", s, flags=re.S):
        _apply_span_blank(buf, m_fc.start(), m_fc.end())

    # 3) HTML comments
    s = "".join(buf)
    for m_hc in re.finditer(r"<!--.*?-->", s, flags=re.S):
        _apply_span_blank(buf, m_hc.start(), m_hc.end())

    # 4) Inline code spans (use CODE_TOK so inline code is never mistaken for inline math!)
    s = "".join(buf)
    for m_ic in re.finditer(r"(`+)[^`\n]+?\1", s):
        _apply_span_blank(buf, m_ic.start(), m_ic.end(), head=CODE_TOK)

    # 5) GFM table alignment rows & horizontal rules (prevent --- false em-dashes!)
    s = "".join(buf)
    for m_tr in re.finditer(r"(?m)^[ \t]*\|?(?:[ \t]*:?-+:?[ \t]*\|)+[ \t]*:?-+:?[ \t]*\|?[ \t]*$", s):
        _apply_span_blank(buf, m_tr.start(), m_tr.end())
    for m_hr in re.finditer(r"(?m)^[ \t]*(?:---+|\*\*\*+|___+)[ \t]*$", s):
        _apply_span_blank(buf, m_hr.start(), m_hr.end())

    # 6) Escaped \$ before math
    s = "".join(buf)
    for m_esc in re.finditer(r"\\[$*_`\\]", s):
        if not is_escaped(s, m_esc.start()):
            _apply_span_blank(buf, m_esc.start(), m_esc.end())

    # 7) Math blocks $$...$$ and $...$
    math_counts: Counter = Counter()
    s = "".join(buf)
    for m_dd in re.finditer(r"\$\$(?P<body>.*?)\$\$", s, flags=re.S):
        body = m_dd.group("body")
        _record_math_expr(body, math_counts)
        pm = TRAIL_PUNCT_RE.search(body)
        _apply_span_blank(buf, m_dd.start(), m_dd.end(), head=DISPLAY_TOK, tail=pm.group(1) if pm else "")

    s = "".join(buf)
    for m_im in re.finditer(r"\$(?:(?!\n[ \t]*\n)[^$\n])+\$", s):
        _record_math_expr(m_im.group(0)[1:-1], math_counts)
        _apply_span_blank(buf, m_im.start(), m_im.end(), head=INLINE_TOK)

    # 8) Pandoc citations [@key1; @key2] & Markdown links [text](url)
    cite_counts: Counter = Counter()
    s = "".join(buf)
    for m_pc in re.finditer(r"\[(@[^\]]+)\]", s):
        for part in re.findall(r"@([A-Za-z0-9_:.#$%&\-+?<>~/]+)", m_pc.group(1)):
            cite_counts[part] += 1
        _apply_span_blank(buf, m_pc.start(), m_pc.end(), head=REF_TOK)

    s = "".join(buf)
    for m_lk in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", s):
        # Keep link text, blank '[' and '](url)'
        buf[m_lk.start()] = " "
        _apply_span_blank(buf, m_lk.end(1), m_lk.end())

    # 9) Numbers inventory
    s = "".join(buf)
    number_counts: Counter = Counter(NUMBER_RE.findall(s))

    # 10) Markdown headings (#, ##, ###, #### — strictly single-line [ \t]+)
    headings: list[HeadingSpan] = []
    for m_h in re.finditer(r"(?m)^[ \t]*(#{1,6})[ \t]+([^\n]+)$", s):
        lvl = min(len(m_h.group(1)), 4)
        title = m_h.group(2).strip().rstrip("#").strip()
        line_no = bisect.bisect_right(newlines, m_h.start()) + 1
        headings.append(HeadingSpan(lvl, title, m_h.start(), m_h.end(), line_no))
        _apply_span_blank(buf, m_h.start(), m_h.end())

    # 11) Bold-colon list items (- **Label**: ...)
    s = "".join(buf)
    bold_list_items = [
        m.start()
        for m in re.finditer(r"(?m)^[ \t]*[-*+][ \t]+\*\*[^*\n]{2,65}\*\*[ \t]*[:—-]", s)
    ]

    # Strip remaining * / _ emphasis markers
    for i, ch in enumerate(buf):
        if ch in "*_|":
            buf[i] = " "

    return LexedDocument(
        path=path,
        is_tex=False,
        raw=raw,
        masked_prose="".join(buf),
        newline_offsets=newlines,
        protected_ranges=prot_ranges,
        protected_slices=prot_slices,
        headings=headings,
        bold_list_items=bold_list_items,
        cite_counts=cite_counts,
        math_counts=math_counts,
        number_counts=number_counts,
        hidden_prompt_hits=hidden_hits,
    )


def lex_file(
    path: pathlib.Path,
    encoding: str = "utf-8-sig",
    follow_inputs: bool = False,
    root_dir: pathlib.Path | None = None,
    _seen: set[pathlib.Path] | None = None,
    _depth: int = 0,
) -> tuple[list[LexedDocument], list[str]]:
    """Lex a single file or a multi-file LaTeX project (with --follow-inputs)."""
    resolved = path.resolve()
    if root_dir is None:
        root_dir = resolved.parent
    if _seen is None:
        _seen = set()

    if resolved in _seen:
        return [], [f"Cyclic input skipped: {resolved}"]
    if _depth > 20:
        return [], [f"Maximum input recursion depth (20) exceeded at {resolved}"]
    _seen.add(resolved)

    suffix = resolved.suffix.lower()
    if suffix in {".tex", ".ltx"}:
        is_tex = True
    elif suffix in {".md", ".markdown", ".rmd", ".qmd", ".txt"}:
        is_tex = False
    else:
        raise ValueError(f"Unsupported manuscript file extension {suffix!r} for {path} (expected .tex, .md, .Rmd, .qmd).")

    raw = read_manuscript_text(resolved, encoding=encoding)
    doc = lex_tex(raw, str(path)) if is_tex else lex_markdown(raw, str(path))
    docs = [doc]
    unresolved: list[str] = []

    if is_tex and follow_inputs and doc.input_targets:
        for rel_target, line_no in doc.input_targets:
            if "\\" in rel_target and any(c in rel_target for c in "{}$"):
                unresolved.append(f"{path}:{line_no}: dynamic TeX input {rel_target!r}")
                continue
            cand = (resolved.parent / rel_target)
            if cand.suffix.lower() in {".bbl", ".ind", ".gls", ".sty", ".cls"}:
                continue
            if not cand.suffix:
                cand = cand.with_suffix(".tex")
            try:
                cand_res = cand.resolve()
                cand_res.relative_to(root_dir.resolve())
            except ValueError:
                unresolved.append(f"{path}:{line_no}: input {rel_target!r} escapes project root {root_dir}")
                continue
            if not cand_res.exists():
                unresolved.append(f"{path}:{line_no}: missing input file {rel_target!r}")
                continue
            sub_docs, sub_unres = lex_file(
                cand_res,
                encoding=encoding,
                follow_inputs=True,
                root_dir=root_dir,
                _seen=_seen,
                _depth=_depth + 1,
            )
            docs.extend(sub_docs)
            unresolved.extend(sub_unres)

    return docs, unresolved
