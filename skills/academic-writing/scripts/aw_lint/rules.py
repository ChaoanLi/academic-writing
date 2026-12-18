"""Prose, structural, mathematical-grammar, and proof diagnostics on LexedDocument."""
from __future__ import annotations

import math
import re
from dataclasses import asdict, dataclass

from .lexer import CODE_TOK, DISPLAY_TOK, INLINE_TOK, REF_TOK, LexedDocument
from .profiles import load_standard_terms

ABBREV_RE = re.compile(
    r"\b(?:e\.g|i\.e|cf|resp|vs|et\s+al|Fig|Figs|Eq|Eqs|Sec|Secs|Thm|Thms|Lem|Lems|Prop|Props|Cor|Def|Defs|Assump|Ch|No|Vol|pp|Dr|Prof|Mr|Mrs|Ms|approx)\."
)

WORD_RE = re.compile(r"\b(?:[A-Za-z]{2,}|[aAI])\b")

STOCK_CLICHES = [
    ("AW201", "WARNING", "AI buzzword", re.compile(r"\bdelve[sd]?\b|\bdelving\b", re.I)),
    ("AW201", "WARNING", "AI buzzword", re.compile(r"\bunderscore[sd]?\b|\bunderscoring\b", re.I)),
    ("AW201", "WARNING", "AI buzzword", re.compile(r"\btapestr(?:y|ies)\b", re.I)),
    ("AW201", "WARNING", "AI buzzword", re.compile(r"\btestament\b", re.I)),
    ("AW201", "WARNING", "AI buzzword", re.compile(r"\bholistic(?:ally)?\b", re.I)),
    (
        "AW201",
        "WARNING",
        "AI buzzword",
        re.compile(r"\bsynerg(?:y|istic|istically)\b(?!\s+(?:interaction|effect)s?\b)", re.I),
    ),
    ("AW201", "WARNING", "AI buzzword", re.compile(r"\bparadigm\s+shifts?\b", re.I)),
    ("AW201", "WARNING", "AI buzzword", re.compile(r"\bsheds?\s+light\s+on\b", re.I)),
    ("AW201", "WARNING", "AI buzzword", re.compile(r"\bpaves?\s+the\s+way\b", re.I)),
    ("AW201", "WARNING", "AI buzzword", re.compile(r"\bcornerstones?\b", re.I)),
    ("AW201", "REVIEW", "AI transition", re.compile(r"\b(?:notably|crucially|intriguingly|remarkably)\b", re.I)),
    (
        "AW201",
        "WARNING",
        "Inflated 'pivotal' (non-statistical)",
        re.compile(
            r"(?<!asymptotically\s)(?<!exact\s)\bpivotal\b"
            r"(?!\s+(?:quantit(?:y|ies)|statistics?|bootstraps?|inference|distributions?|methods?|tests?|variables?|pivots?)\b)",
            re.I,
        ),
    ),
    (
        "AW202",
        "WARNING",
        "Contrastive cliché",
        re.compile(r"\bnot\s+only\b[^.?!]{1,120}\bbut\s+(?:it\s+|they\s+|also\s+)?also\b", re.I),
    ),
    (
        "AW202",
        "WARNING",
        "Contrastive cliché",
        re.compile(r"\bnot\s+merely\b[^.?!]{1,120}\b(?:but|it\s+is)\b", re.I),
    ),
    (
        "AW202",
        "REVIEW",
        "Formulaic opener",
        re.compile(
            r"\bin\s+recent\s+years,\s+[^.?!]{3,80}\bhas\s+attracted\s+(?:increasing|considerable|significant|growing|widespread)\s+attention\b"
            r"|\bwith\s+the\s+rapid\s+development\s+of\b",
            re.I,
        ),
    ),
]

THROAT_CLEARING = [
    ("AW204", "WARNING", "Throat-clearing", re.compile(r"\bit\s+is\s+worth\s+(?:noting|mentioning|emphasizing|pointing\s+out)\b", re.I)),
    ("AW204", "WARNING", "Throat-clearing", re.compile(r"\bit\s+is\s+important\s+to\s+(?:note|emphasize|mention|stress|acknowledge)\b", re.I)),
    ("AW204", "WARNING", "Throat-clearing", re.compile(r"\bit\s+should\s+be\s+(?:noted|emphasized|mentioned|acknowledged)\b", re.I)),
    ("AW204", "WARNING", "Throat-clearing", re.compile(r"\bone\s+(?:must|should)\s+(?:bear\s+in\s+mind|acknowledge)\b", re.I)),
    ("AW204", "REVIEW", "Vague hedge", re.compile(r"\bto\s+some\s+extent\b", re.I)),
]

MILD_COND_RE = re.compile(r"\bunder\s+mild\s+(?:regularity\s+)?(?:conditions|assumptions)\b", re.I)
EXPLICIT_ASSUMP_ANCHOR_RE = re.compile(
    rf"(?:\b(?:Assumptions?|Conditions?)\s+(?:\d+[A-Za-z]?|[A-Z]\d*)\b|\b(?:Assumptions?|Conditions?)\s*{REF_TOK}|{REF_TOK})",
    re.I,
)

SHALLOW_PARTICIPIAL_RE = re.compile(
    r",\s*(?:highlighting|underscoring|showcasing|demonstrating\s+the\s+effectiveness\s+of|ensuring\s+robustness)\b",
    re.I,
)

REVISION_NARRATIVE_RE = re.compile(
    r"\bin\s+this\s+revision\b|\bin\s+the\s+revised\s+manuscript\b|\bwe\s+have\s+added\s+a\s+new\s+experiment\b|\bunlike\s+the\s+previous\s+version\b",
    re.I,
)

META_NARRATION_RE = re.compile(
    r"\bin\s+this\s+(?:section|subsection),\s+we\s+will\s+(?:discuss|present|introduce|describe)\b"
    r"|\bthe\s+(?:following|below)\s+(?:table|figure|paragraph)\s+(?:presents|describes|shows|compares)\b",
    re.I,
)

CONTRACTION_RE = re.compile(
    r"\b(?:isn['’]t|aren['’]t|wasn['’]t|weren['’]t|don['’]t|doesn['’]t|didn['’]t|"
    r"can['’]t|couldn['’]t|won['’]t|wouldn['’]t|shouldn['’]t|haven['’]t|hasn['’]t|hadn['’]t|"
    r"it['’]s|that['’]s|there['’]s|here['’]s|let['’]s|we['’]re|they['’]re|you['’]re|"
    r"we['’]ve|they['’]ve|I['’]m|we['’]ll|they['’]ll)\b",
    re.I,
)

UNBACKED_COMMON_BELIEF_RE = re.compile(
    r"\b(?:commonly|widely|generally|universally)\s+(?:assumed|believed|accepted|recognized)\b",
    re.I,
)

BUZZWORD_HEAD_NOUNS = {
    "paradigm", "framework", "architecture", "mechanism", "pipeline",
    "engine", "synergy", "landscape", "ecosystem", "tapestry", "nexus",
}

ALLOWED_PROPER_STARTS = {
    "Theorem", "Theorems", "Lemma", "Lemmas", "Proposition", "Propositions",
    "Corollary", "Corollaries", "Assumption", "Assumptions", "Condition", "Conditions",
    "Definition", "Definitions", "Remark", "Remarks", "Example", "Examples",
    "Section", "Sections", "Appendix", "Appendices", "Supplement", "Supplementary",
    "Figure", "Figures", "Table", "Tables", "Algorithm", "Algorithms",
    "Gaussian", "Sobolev", "Hilbert", "Banach", "Matérn", "Matern", "Bernstein",
    "Hoeffding", "Cauchy", "Schwarz", "Markov", "Monte", "Carlo", "Bayesian",
    "Frequentist", "Euclidean", "Fourier", "Laplace", "Poisson", "Bernoulli",
    "Kolmogorov", "Smirnov", "Arnold", "Cramér", "Cramer", "Rao", "Benjamini",
    "Hochberg", "Kennedy", "Hagan", "Student", "Newton", "Gram", "Mills",
}

PROOF_OUTLINE_RE = re.compile(
    r"(?:\\(?:emph|textit)\s*\{[^}]{3,55}\}\s*[.:]|"
    r"\b(?:in\s+(?:two|three|four|five|\d+)\s+(?:steps|stages|parts)|"
    r"divide\s+the\s+proof|split\s+the\s+proof|we\s+decompose|we\s+split|"
    r"proceed\s+in\s+(?:two|three|four|\d+)\s+(?:steps|stages)|"
    r"proceed\s+by\s+(?:induction|contradiction)|"
    r"first\s+(?:prove|show|establish|bound|isolate)|"
    r"it\s+suffices\s+to\s+(?:show|prove|establish|verify)|"
    r"step\s+1\b|stage\s+1\b|case\s+1\b))",
    re.I,
)


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: str  # ERROR, WARNING, REVIEW, INFO
    tag: str       # OWN or PROT
    path: str
    line: int
    column: int
    match: str
    message: str

    def to_dict(self) -> dict:
        return asdict(self)


def _neutralize_abbrevs(text: str) -> str:
    # Same-length replacement of trailing '.' in abbreviations and '...' ellipses
    t = re.sub(r"\.\.\.", "\u00b7\u00b7\u00b7", text)
    return ABBREV_RE.sub(lambda m: m.group(0)[:-1] + "\u00b7", t)


def analyze_documents(
    docs: list[LexedDocument],
    profile_name: str,
    profile: dict,
    unresolved_inputs: list[str] | None = None,
) -> dict:
    std_terms = load_standard_terms()
    findings: list[Finding] = []

    total_words = 0
    all_sent_lens: list[int] = []
    total_semis = 0
    total_emdashes = 0
    total_moreover = 0
    sec_counts = {1: 0, 2: 0, 3: 0, 4: 0}
    total_bold_items = 0

    all_labels: dict[str, int] = {}
    all_refs: set[str] = set()
    all_cites_total = 0
    all_cites_unique: set[str] = set()

    def add_finding(doc: LexedDocument, offset: int, rule_id: str, severity: str, match: str, message: str) -> None:
        line, col = doc.offset_to_line_col(offset)
        if doc.is_line_ignored(line, rule_id):
            return
        tag = "PROT" if doc.is_protected(offset) else "OWN"
        findings.append(Finding(rule_id, severity, tag, doc.path, line, col, match, message))

    for doc in docs:
        all_cites_total += sum(doc.cite_counts.values())
        all_cites_unique.update(doc.cite_counts.keys())
        for lbl, cnt in doc.label_counts.items():
            all_labels[lbl] = all_labels.get(lbl, 0) + cnt
            if cnt > 1:
                m_dup = re.search(rf"\\label\s*\{{\s*{re.escape(lbl)}\s*\}}", doc.raw)
                off = m_dup.start() if m_dup else 0
                add_finding(doc, off, "AW902", "ERROR", lbl, f"Duplicate \\label{{{lbl}}} defined {cnt} times in {doc.path}.")
        all_refs.update(doc.ref_counts.keys())

        # Hidden prompt injection checks (AW901)
        for line_no, tok in doc.hidden_prompt_hits:
            off = 0 if line_no <= 1 else doc.newline_offsets[min(line_no - 2, len(doc.newline_offsets) - 1)] + 1
            findings.append(
                Finding(
                    "AW901",
                    "ERROR",
                    "OWN",
                    doc.path,
                    line_no,
                    1,
                    tok,
                    "Suspicious hidden-text or prompt-injection pattern inside manuscript.",
                )
            )

        # Math notation & quantifier findings from lexer
        for line_no, kind, snippet in doc.stacked_math_hits:
            if not doc.is_line_ignored(line_no, "AW403"):
                findings.append(Finding("AW403", "REVIEW", "OWN", doc.path, line_no, 1, snippet, f"{kind} in formula; consider flatter notation if readable."))
        for line_no, snippet in doc.quantifier_hits:
            if not doc.is_line_ignored(line_no, "AW402"):
                findings.append(Finding("AW402", "WARNING", "OWN", doc.path, line_no, 1, snippet, "Logic symbol used as prose shorthand; prefer English words ('for all', 'there exists', 'implies')."))
        for line_no, steps in doc.silent_align_hits:
            if not doc.is_line_ignored(line_no, "AW502"):
                findings.append(Finding("AW502", "INFO", "OWN", doc.path, line_no, 1, f"{steps} steps", f"Multi-line display chain ({steps} steps) has no inline \\text/\\intertext; verify prose justifies non-trivial steps."))

        # Citation spacing & \citep grammatical-subject findings (AW210)
        for off, snippet, msg in doc.cite_grammar_hits:
            add_finding(doc, off, "AW210", "WARNING", snippet, msg)

        # Figure & Table craft findings (AW601, AW602, AW603, AW605)
        for off, spec_p in doc.vertical_rule_tables:
            add_finding(doc, off, "AW601", "REVIEW", spec_p, "Table uses vertical lines ('|' or \\vline); remove vertical lines and use booktabs horizontal rules.")
        for off, img_p in doc.raster_figure_hits:
            add_finding(doc, off, "AW602", "REVIEW", img_p, "Raster image (.png/.jpg) in \\includegraphics; export plots and diagrams as vector .pdf (keep raster only for photos/screenshots).")
        for off, cap_p, cap_w in doc.short_caption_hits:
            add_finding(doc, off, "AW603", "REVIEW", f"{cap_w} words: {cap_p}", "Telegraphic figure/table caption (<6 words); make core captions self-contained so readers grasp the setup and takeaway at a glance.")

        # Float-only sections/subsections (AW605)
        if doc.headings and doc.float_records:
            for idx_h, h in enumerate(doc.headings):
                next_h = doc.headings[idx_h + 1] if idx_h + 1 < len(doc.headings) else None
                # Skip parent section if immediately followed by a child subsection with no floats in between
                seg_end = next_h.start if next_h is not None else len(doc.masked_prose)
                enclosed_floats = [fl for fl in doc.float_records if h.end <= fl[0] < seg_end]
                if not enclosed_floats:
                    continue
                # Blank out the float spans inside [h.end, seg_end] to count non-caption body words
                seg_chars = list(doc.masked_prose[h.end:seg_end])
                for fl_s, fl_e, _, _ in enclosed_floats:
                    rel_s = max(0, fl_s - h.end)
                    rel_e = min(len(seg_chars), fl_e - h.end)
                    for k in range(rel_s, rel_e):
                        seg_chars[k] = " "
                non_float_words = WORD_RE.findall("".join(seg_chars))
                if len(non_float_words) < 8:
                    add_finding(doc, h.start, "AW605", "REVIEW", h.title[:60], "Section/subsection contains a figure or table with almost no explanatory body text.")

        # Headings & single-subsection check
        for h in doc.headings:
            sec_counts[h.level] = sec_counts.get(h.level, 0) + 1
            if h.level == 3 and not profile.get("allow_subsubsections", False):
                add_finding(doc, h.start, "AW301", "REVIEW", h.title[:60], f"Subsubsection heading under profile {profile_name!r}; prefer cohesive subsections.")
            if h.level == 4 and not profile.get("allow_paragraph_headings", False):
                add_finding(doc, h.start, "AW301", "REVIEW", h.title[:60], f"Run-in \\paragraph heading under profile {profile_name!r}; prefer topic sentences.")

        # Check section with exactly one subsection
        cur_sec: HeadingSpan | None = None
        sub_cnt = 0
        for h in doc.headings:
            if h.level == 1:
                if cur_sec is not None and sub_cnt == 1:
                    add_finding(doc, cur_sec.start, "AW302", "REVIEW", cur_sec.title[:60], "Section contains only a single subsection; either add sibling subsections or remove the lonely subheading.")
                cur_sec = h
                sub_cnt = 0
            elif h.level == 2:
                sub_cnt += 1
        if cur_sec is not None and sub_cnt == 1:
            add_finding(doc, cur_sec.start, "AW302", "REVIEW", cur_sec.title[:60], "Section contains only a single subsection; either add sibling subsections or remove the lonely subheading.")

        total_bold_items += len(doc.bold_list_items)
        if not profile.get("allow_bold_list_leads", False) and len(doc.bold_list_items) >= 3:
            add_finding(doc, doc.bold_list_items[0], "AW301", "REVIEW", "bold-led list", f"{len(doc.bold_list_items)} bold-lead list items; consider cohesive paragraphs unless listing formal contributions or axioms.")

        # Proof roadmap checks (AW501)
        min_pf_words = profile.get("proof_outline_review_words", 180)
        min_pf_disp = profile.get("proof_outline_review_displays", 4)
        for pf in doc.proofs:
            if (pf.word_count >= min_pf_words or pf.display_count >= min_pf_disp) and not PROOF_OUTLINE_RE.search(pf.opening_text):
                add_finding(
                    doc,
                    pf.start,
                    "AW501",
                    "REVIEW",
                    pf.opening_text[:70],
                    f"Substantial proof ({pf.word_count} prose words, {pf.display_count} displays) lacks an opening outline or stage decomposition.",
                )

        # Prose words, punctuation, and sentence/paragraph analysis on unified masked_prose
        mp = doc.masked_prose
        doc_words = WORD_RE.findall(mp)
        total_words += len(doc_words)

        # Exclude citation-separator semicolons: REF_TOK ; REF_TOK
        mp_no_cit_semi = re.sub(rf"{REF_TOK}\s*;", f"{REF_TOK} ", mp)
        doc_semis = mp_no_cit_semi.count(";")
        total_semis += doc_semis

        # Em-dashes: ---, —, or spaced -- / spaced en-dash
        for m_em in re.finditer(r"---|—|(?<=\w)[ \t]+(?:--|–)[ \t]+(?=\w)", mp):
            total_emdashes += 1
            add_finding(doc, m_em.start(), "AW103", "INFO", m_em.group(0).strip(), "Em-dash parenthetical; verify whether commas, parentheses, or a separate sentence is clearer.")

        # Paragraph-by-paragraph scans (preserving exact offsets!)
        for m_para in re.finditer(r"(?:[^\n][^\n]*\n?)+", mp):
            p_text = m_para.group(0)
            if not WORD_RE.search(p_text):
                continue
            p_start = m_para.start()
            p_no_cit = re.sub(rf"{REF_TOK}\s*;", f"{REF_TOK} ", p_text)
            if p_no_cit.count(";") >= 2:
                semi_pos = p_no_cit.find(";")
                add_finding(doc, p_start + max(0, semi_pos), "AW102", "REVIEW", "; ... ;", "Paragraph uses multiple prose semicolons; consider splitting independent clauses with periods.")

            # Connective clustering inside one paragraph
            moreovers = list(re.finditer(r"\bmoreover\b", p_text, flags=re.I))
            total_moreover += len(moreovers)
            conn_cluster = list(re.finditer(r"\b(?:moreover|furthermore|additionally)\b", p_text, flags=re.I))
            if len(conn_cluster) >= 2:
                add_finding(
                    doc,
                    p_start + conn_cluster[1].start(),
                    "AW203",
                    "REVIEW",
                    conn_cluster[1].group(0),
                    f"Stacked additive connectors ({len(conn_cluster)} in one paragraph); let causal sentence order carry transitions.",
                )

        # Pattern scans across whole masked_prose (finds multi-line matches & multiple hits per line!)
        for rule_id, sev, label, pat in STOCK_CLICHES:
            for m in pat.finditer(mp):
                add_finding(doc, m.start(), rule_id, sev, " ".join(m.group(0).split()), f"{label}: prefer plain, evidence-specific phrasing.")

        for rule_id, sev, label, pat in THROAT_CLEARING:
            for m in pat.finditer(mp):
                add_finding(doc, m.start(), rule_id, sev, " ".join(m.group(0).split()), f"{label}: state the claim directly.")

        for m_mc in MILD_COND_RE.finditer(mp):
            if doc.is_in_abstract(m_mc.start()):
                continue
            # Restrict anchor search strictly to the enclosing sentence
            sent_l = max(mp.rfind(".", 0, m_mc.start()), mp.rfind("!", 0, m_mc.start()), mp.rfind("?", 0, m_mc.start()), mp.rfind("\n\n", 0, m_mc.start()))
            sent_l = 0 if sent_l < 0 else sent_l + 1
            next_stops = [p for p in (mp.find(".", m_mc.end()), mp.find("!", m_mc.end()), mp.find("?", m_mc.end()), mp.find("\n\n", m_mc.end())) if p >= 0]
            sent_r = min(next_stops) if next_stops else len(mp)
            window = mp[sent_l:sent_r]
            if not EXPLICIT_ASSUMP_ANCHOR_RE.search(window):
                add_finding(
                    doc,
                    m_mc.start(),
                    "AW204",
                    "WARNING",
                    m_mc.group(0),
                    "Unanchored 'under mild conditions' in body text; cite the specific numbered Assumption or Condition.",
                )

        for m_sp in SHALLOW_PARTICIPIAL_RE.finditer(mp):
            add_finding(doc, m_sp.start(), "AW205", "REVIEW", m_sp.group(0).strip(), "Trailing participial commentary; keep only if it states an independent, verifiable consequence.")

        for m_rn in REVISION_NARRATIVE_RE.finditer(mp):
            if profile_name != "proposal":
                add_finding(doc, m_rn.start(), "AW207", "WARNING", m_rn.group(0), "Revision narrative inside manuscript prose; move change explanations to the response letter.")

        for m_mn in META_NARRATION_RE.finditer(mp):
            add_finding(doc, m_mn.start(), "AW303", "REVIEW", " ".join(m_mn.group(0).split()), "Meta-document narration; lead directly with the mathematical object or empirical finding.")

        for m_ct in CONTRACTION_RE.finditer(mp):
            add_finding(doc, m_ct.start(), "AW208", "WARNING", m_ct.group(0), "Contraction in academic prose; expand to full form (e.g., 'do not', 'is not', 'cannot').")

        for m_cb in UNBACKED_COMMON_BELIEF_RE.finditer(mp):
            sent_l = max(mp.rfind(".", 0, m_cb.start()), mp.rfind("!", 0, m_cb.start()), mp.rfind("?", 0, m_cb.start()), mp.rfind("\n\n", 0, m_cb.start()))
            sent_l = 0 if sent_l < 0 else sent_l + 1
            next_stops = [p for p in (mp.find(".", m_cb.end()), mp.find("!", m_cb.end()), mp.find("?", m_cb.end()), mp.find("\n\n", m_cb.end())) if p >= 0]
            sent_r = min(next_stops) if next_stops else len(mp)
            if REF_TOK not in mp[sent_l:sent_r]:
                add_finding(
                    doc,
                    m_cb.start(),
                    "AW209",
                    "REVIEW",
                    m_cb.group(0),
                    "Claim of what is 'commonly assumed / widely believed' without an in-sentence citation; cite a source or rephrase directly.",
                )

        # Coined Title-Case noun clusters (AW206)
        neut = _neutralize_abbrevs(mp)
        for m_tc in re.finditer(r"\b([A-Z][a-z]{2,}(?:[-\s]+[A-Z][a-z]{2,}){2,})\b", neut):
            phrase = " ".join(m_tc.group(1).split())
            norm_phrase = phrase.lower()
            if norm_phrase in std_terms:
                continue
            tokens = re.split(r"[-\s]+", phrase)
            if tokens[0] in ALLOWED_PROPER_STARTS:
                continue
            if any(
                k in phrase
                for k in ("University", "Department", "Institute", "Laboratory", "Foundation", "Society", "Journal", "Annals", "Academy", "Center", "School", "College")
            ):
                continue
            if tokens[-1].lower() in BUZZWORD_HEAD_NOUNS or any(t.lower() in BUZZWORD_HEAD_NOUNS for t in tokens):
                add_finding(
                    doc,
                    m_tc.start(),
                    "AW206",
                    "WARNING",
                    phrase,
                    "Suspected coined Title-Case buzzword label; prefer standard lowercase mathematical terms.",
                )

        # Sentence segmentation (linear-time, zero-backtracking, abbreviation-safe) for AW401 / AW104
        max_slen = profile.get("long_sentence_words", 42)
        for m_pblock in re.finditer(r"(?:[^\n][^\n]*\n?)+", neut):
            pb_txt = m_pblock.group(0)
            pb_off = m_pblock.start()
            for m_sent in re.finditer(r"[^.!?]+[.!?]", pb_txt):
                s_txt = m_sent.group(0)
                s_strip = s_txt.lstrip()
                lead_ws = len(s_txt) - len(s_strip)
                s_off = pb_off + m_sent.start() + lead_ws

                # Symbol-start sentence check: begins with INLINE_TOK
                if s_strip.startswith(INLINE_TOK):
                    raw_near = doc.raw[s_off : min(len(doc.raw), s_off + 30)]
                    if not re.match(r"^\$\s*\\(?:square|Box|blacksquare|qed)\b", raw_near):
                        add_finding(
                            doc,
                            s_off,
                            "AW401",
                            "WARNING",
                            raw_near.splitlines()[0][:50] if raw_near else "$...$",
                            "Sentence begins with a mathematical symbol; add a leading type noun or 'Here'/'Let' (Knuth-Halmos rule).",
                        )

                w_in_sent = len(WORD_RE.findall(s_strip)) + s_strip.count(INLINE_TOK) + s_strip.count(CODE_TOK)
                if w_in_sent >= 2:
                    all_sent_lens.append(w_in_sent)
                    if w_in_sent > max_slen:
                        add_finding(
                            doc,
                            s_off,
                            "AW104",
                            "REVIEW",
                            f"{w_in_sent} words",
                            f"Long sentence ({w_in_sent} words > {max_slen}); consider splitting if it stacks multiple subordinate clauses.",
                        )

    # Cross-file unresolved reference check (AW903) and unreferenced figure/table check (AW604)
    if docs and docs[0].is_tex and not unresolved_inputs:
        has_unfollowed = any(d.input_targets for d in docs) and len(docs) == 1
        if not has_unfollowed:
            for r_key in sorted(all_refs - set(all_labels.keys())):
                findings.append(
                    Finding(
                        "AW903",
                        "WARNING",
                        "OWN",
                        docs[0].path,
                        1,
                        1,
                        r_key,
                        f"Reference to undefined label {r_key!r} across scanned files.",
                    )
                )
            for doc in docs:
                for fl_start, _, fl_env, fl_labels in doc.float_records:
                    if not fl_labels:
                        add_finding(
                            doc,
                            fl_start,
                            "AW604",
                            "REVIEW",
                            fl_env,
                            f"Float ({fl_env}) has no \\label and cannot be referenced in text; every figure and table should be referenced.",
                        )
                    elif not any(lbl in all_refs for lbl in fl_labels):
                        add_finding(
                            doc,
                            fl_start,
                            "AW604",
                            "WARNING",
                            ",".join(fl_labels),
                            f"Float ({fl_env} {fl_labels[0]!r}) is never referenced in body text.",
                        )

    # Document-level density advisories (skipped if snippet profile or empty prose)
    total_headings = sum(sec_counts.values())
    words_per_heading = (total_words / total_headings) if (total_headings > 0 and total_words > 0) else None
    semi_per_1k = (total_semis * 1000.0 / total_words) if total_words > 0 else None
    emdash_per_1k = (total_emdashes * 1000.0 / total_words) if total_words > 0 else None
    moreover_per_10k = (total_moreover * 10000.0 / total_words) if total_words > 0 else None

    if profile.get("enable_document_metrics", True) and total_words >= 400 and docs:
        h_min = profile.get("heading_words_review_below", 250)
        if words_per_heading is not None and total_headings >= 3 and words_per_heading < h_min:
            findings.append(
                Finding(
                    "AW301",
                    "REVIEW",
                    "OWN",
                    docs[0].path,
                    1,
                    1,
                    f"{words_per_heading:.0f} words/heading",
                    f"High heading fragmentation ({words_per_heading:.0f} words/heading < {h_min} advisory threshold for {profile_name!r}).",
                )
            )
        s_max = profile.get("semicolon_review_per_1k", 4.0)
        if semi_per_1k is not None and semi_per_1k > s_max:
            findings.append(
                Finding(
                    "AW101",
                    "REVIEW",
                    "OWN",
                    docs[0].path,
                    1,
                    1,
                    f"{semi_per_1k:.2f}/1k",
                    f"Elevated prose semicolon rate ({semi_per_1k:.2f}/1k words > {s_max:.2f}).",
                )
            )
        e_max = profile.get("emdash_review_per_1k", 0.5)
        if emdash_per_1k is not None and emdash_per_1k > e_max:
            findings.append(
                Finding(
                    "AW103",
                    "REVIEW",
                    "OWN",
                    docs[0].path,
                    1,
                    1,
                    f"{emdash_per_1k:.2f}/1k",
                    f"Elevated em-dash rate ({emdash_per_1k:.2f}/1k words > {e_max:.2f}).",
                )
            )
        m_max = profile.get("moreover_review_per_10k", 4.0)
        if moreover_per_10k is not None and total_moreover >= 3 and moreover_per_10k > m_max:
            findings.append(
                Finding(
                    "AW203",
                    "REVIEW",
                    "OWN",
                    docs[0].path,
                    1,
                    1,
                    f"{total_moreover} occurrences",
                    f"Frequent 'Moreover' usage ({total_moreover} times, {moreover_per_10k:.1f}/10k words).",
                )
            )

    scount = len(all_sent_lens)
    avg_slen = (sum(all_sent_lens) / scount) if scount > 0 else None
    std_slen = (
        math.sqrt(sum((x - avg_slen) ** 2 for x in all_sent_lens) / scount)
        if (scount > 1 and avg_slen is not None)
        else None
    )

    findings.sort(key=lambda f: (f.path, f.line, f.column, f.rule_id))

    return {
        "schema_version": "1.0",
        "profile": profile_name,
        "coverage": {
            "files_scanned": [d.path for d in docs],
            "unresolved_inputs": list(unresolved_inputs or []),
        },
        "metrics": {
            "prose_words": total_words,
            "sentences": scount,
            "mean_sentence_words": round(avg_slen, 2) if avg_slen is not None else None,
            "sd_sentence_words": round(std_slen, 2) if std_slen is not None else None,
            "headings": {
                "section": sec_counts[1],
                "subsection": sec_counts[2],
                "subsubsection": sec_counts[3],
                "paragraph": sec_counts[4],
                "total": total_headings,
            },
            "bold_list_items": total_bold_items,
            "words_per_heading": round(words_per_heading, 1) if words_per_heading is not None else None,
            "semicolons": total_semis,
            "semicolons_per_1k": round(semi_per_1k, 2) if semi_per_1k is not None else None,
            "emdashes": total_emdashes,
            "emdashes_per_1k": round(emdash_per_1k, 2) if emdash_per_1k is not None else None,
            "moreover_count": total_moreover,
            "citations_total": all_cites_total,
            "citations_unique": len(all_cites_unique),
            "labels_total": sum(all_labels.values()),
            "labels_unique": len(all_labels),
        },
        "findings": [f.to_dict() for f in findings],
    }
