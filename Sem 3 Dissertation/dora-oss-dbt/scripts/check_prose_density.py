#!/usr/bin/env python3
"""Prose-density ("water") gate for dissertation.tex / paper-draft/main.tex.

Motivation: an LLM (or a tired human) pads academic prose with hedging
filler when a formulation is vague, politeness defaults kick in, or a
concrete number isn't at hand -- exactly the failure mode this project's
other gates (number-gate, citation-gate, anon-gate) were built to catch
mechanically instead of by feel. This gate does the same for filler
phrases: it can't judge whether a sentence is *well-argued*, but it can
count, cheaply and reproducibly, how many stock hedges/fillers it uses
instead of a plain verb or a concrete number.

Usage: check_prose_density.py [--tex PATH] [--section-chars N]

Tiers, same convention as check_anonymization.py:
  - DENYLIST: near-always-cuttable filler phrases with a concrete rewrite.
    Reported as WARN (informational -- never fails the gate; a human still
    decides what to cut, this just makes "how much water is here" visible
    instead of a feeling).
  - SOFT_PATTERNS: vague-quantifier words that are fine in some contexts
    (e.g. "various configurations" naming an actual list right after) and
    padding in others (e.g. "a wide range of factors" naming none) --
    flagged for a human glance, not auto-counted as certain water.

Strips LaTeX commands/math/comments/citations first (regex-based, not a
full TeX parser -- good enough to avoid flagging a macro name as prose).
Does NOT touch the Greek abstract (comma-decimal, \\textlatin{} -- a
different language with different hedging idioms, out of scope here).

This is NOT wired into `mise run thesis-done` as a blocking check -- it's
diagnostic. Run it manually when editing prose, or add it to thesis-done
yourself if you want it to print on every build.
"""
import re
import sys
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
TEX_DEFAULT = ROOT / "dissertation.tex"
OK, WARN = "  ok ", "warn "

# (phrase, concrete rewrite) -- near-always cuttable, no information lost.
DENYLIST = [
    ("it is important to note that", "delete, or state the fact directly"),
    ("it should be noted that", "delete, or state the fact directly"),
    ("it is worth noting that", "delete, or state the fact directly"),
    ("it is worth mentioning that", "delete, or state the fact directly"),
    ("needless to say", "delete"),
    ("it goes without saying", "delete"),
    ("in order to", "to"),
    ("due to the fact that", "because"),
    ("despite the fact that", "although"),
    ("owing to the fact that", "because"),
    ("at this point in time", "now"),
    ("in the event that", "if"),
    ("with regard to", "regarding / on"),
    ("with respect to", "regarding / on"),
    ("in terms of", "name the actual metric instead"),
    ("it can be argued that", "state the claim directly, or cite who argues it"),
    ("one could argue that", "state the claim directly, or cite who argues it"),
    ("each and every", "each"),
    ("first and foremost", "first"),
    ("in today's world", "delete, or name the actual period"),
    ("in modern society", "delete, or name the actual period"),
    ("plays a crucial role", "name the mechanism instead"),
    ("plays a key role", "name the mechanism instead"),
    ("plays a significant role", "name the mechanism instead"),
    ("plays an important role", "name the mechanism instead"),
]

# Vague-quantifier words: fine when followed by an actual enumerated list
# or a number close by, padding when they stand in for one. Flag always,
# let a human judge the specific instance -- cheap grep can't tell.
SOFT_PATTERNS = [
    (r"\ba wide range of\b", "vague quantifier -- name the range or the count"),
    (r"\ba variety of\b", "vague quantifier -- name the items or the count"),
    (r"\ba number of\b", "vague quantifier -- give the actual number"),
    (r"\ba plethora of\b", "vague quantifier, also a cliche"),
    (r"\bnumerous\b", "vague quantifier -- give the actual count"),
    (r"\bvarious\b", "vague quantifier -- name them or give the count"),
    (r"\barguably\b", "hedge -- commit to the claim or cite who argues it"),
    (r"\bto some extent\b", "hedge -- quantify the extent or drop the hedge"),
    (r"\bin many ways\b", "hedge -- name the ways or drop it"),
]

# Stripped before scanning: comments, math, citation/ref macros, and a
# handful of common structural commands whose ARGUMENT is prose we DO want
# to keep scanning (so we strip the command name, not the braces' contents).
_RE_COMMENT = re.compile(r"(?<!\\)%.*$", re.MULTILINE)
_RE_MATH = re.compile(r"\$[^$]*\$|\\\[.*?\\\]", re.DOTALL)
_RE_CITE_REF = re.compile(r"\\(?:cite[tp]?|ref|label|S?ref)\{[^}]*\}")
_RE_CMD_NAME = re.compile(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?")


def strip_latex(text: str) -> str:
    text = _RE_COMMENT.sub("", text)
    text = _RE_MATH.sub(" ", text)
    text = _RE_CITE_REF.sub(" ", text)
    text = _RE_CMD_NAME.sub(" ", text)
    text = text.replace("{", " ").replace("}", " ")
    return text


def main() -> int:
    args = sys.argv[1:]
    tex_path = TEX_DEFAULT
    i = 0
    while i < len(args):
        if args[i] == "--tex":
            tex_path = Path(args[i + 1]); i += 2
        else:
            print(__doc__)
            return 2

    if not tex_path.exists():
        print(f"{WARN}density-gate: file not found: {tex_path}")
        return 1

    raw_lines = tex_path.read_text().splitlines()
    denylist_hits = Counter()
    soft_hits = Counter()
    total_denylist = 0
    total_soft = 0

    for lineno, line in enumerate(raw_lines, start=1):
        stripped = strip_latex(line)
        lower = stripped.lower()
        for phrase, rewrite in DENYLIST:
            count = lower.count(phrase)
            if count:
                denylist_hits[phrase] += count
                total_denylist += count
                print(f"{WARN}density-gate:{lineno}: '{phrase}' -> {rewrite}")
        for pattern, reason in SOFT_PATTERNS:
            matches = re.findall(pattern, stripped, re.IGNORECASE)
            if matches:
                soft_hits[pattern] += len(matches)
                total_soft += len(matches)

    full_text = strip_latex(tex_path.read_text())
    word_count = len(full_text.split())

    print(f"\ndensity-gate: {total_denylist} denylist hit(s) (cuttable filler), "
          f"{total_soft} soft-pattern hit(s) (vague quantifiers, need human judgment)")
    print(f"density-gate: approx {word_count} words scanned (rough split-on-whitespace "
          f"count, not the detex/texcount figure used for the official word-count check)")
    if word_count:
        rate = 1000 * (total_denylist + total_soft) / word_count
        print(f"density-gate: {rate:.2f} filler hits per 1,000 words")

    if denylist_hits:
        print("\nTop denylist offenders:")
        for phrase, count in denylist_hits.most_common(10):
            print(f"  {count:3d}x  {phrase}")
    if soft_hits:
        print("\nTop soft-pattern offenders:")
        for pattern, count in soft_hits.most_common(10):
            print(f"  {count:3d}x  {pattern}")

    return 0  # diagnostic only -- never fails the build


if __name__ == "__main__":
    sys.exit(main())
