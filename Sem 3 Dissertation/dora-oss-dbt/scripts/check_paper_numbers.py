#!/usr/bin/env python3
"""Paper number gate. Every statistical number in the paper draft must trace to
claims.yaml (as a \\macro) or be explicitly whitelisted — no silently hand-typed
headline numbers that can drift from the source data.

Usage: check_paper_numbers.py [--file PATH]

Scans ../paper-draft/main.tex (or --file) for bare numeric literals outside
structural/layout contexts (comments, bibliography, \\includegraphics, \\vspace,
\\label/\\ref/\\cite/\\url arguments, table column specs). Every remaining bare
number is cross-checked against claims.yaml's registered values:

  - If it matches a registered claim's value exactly: FAIL, "use \\<macro> instead"
    (strong signal — this is very likely supposed to be macro-sourced).
  - If it doesn't match any claim: WARN, "unregistered number — verify or whitelist"
    (weaker signal — could be a legitimate structural/prose number).

Suppress a specific line with a trailing comment: % ORPHAN-OK: <reason>

Exit code is non-zero only on FAIL (an exact match to a known claim value that
isn't using its macro) — WARNs are informational and don't fail the gate, since
not every bare integer in prose is a tracked statistic.
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PAPER_DEFAULT = ROOT.parent / "paper-draft" / "main.tex"
OK, FAIL, WARN = "  ok ", "FAIL ", "warn "

NUMBER_RE = re.compile(r"(?<![\\\w.])-?\d[\d,]*(?:\.\d+)?(?!\w)")

# Commands whose arguments are layout/structural, not data — a numeric literal
# inside one of these is never a headline statistic.
LAYOUT_CMDS = (
    "vspace", "hspace", "includegraphics", "footnotesize", "scriptsize",
    "tiny", "small", "large", "Large", "LARGE", "huge", "Huge",
    "label", "ref", "cite", "citep", "citet", "url", "href",
    "begin", "end", "input", "documentclass", "usepackage",
    "newcommand", "renewcommand", "setlength", "addtolength",
    "rule", "linewidth", "textwidth", "columnwidth",
)


def strip_comments(text: str) -> str:
    """Remove unescaped-% comments line by line, preserving line numbers."""
    out = []
    for line in text.splitlines():
        # crude but sufficient: split on first un-escaped %
        i = 0
        while True:
            idx = line.find("%", i)
            if idx == -1:
                out.append(line)
                break
            if idx > 0 and line[idx - 1] == "\\":
                i = idx + 1
                continue
            out.append(line[:idx])
            break
    return "\n".join(out)


def strip_layout_commands(text: str) -> str:
    """Blank out arguments of known layout/structural commands so their
    numeric content never reaches the bare-number scan."""
    pattern = re.compile(
        r"\\(" + "|".join(LAYOUT_CMDS) + r")\*?(\[[^\]]*\])?\{([^{}]*)\}"
    )

    def blank(m):
        whole = m.group(0)
        arg_start = whole.find("{")
        return whole[:arg_start] + "{" + re.sub(r"\d", "#", whole[arg_start + 1:])

    prev = None
    while prev != text:
        prev = text
        text = pattern.sub(blank, text)
    return text


def strip_bibliography(text: str) -> str:
    return re.sub(
        r"\\begin\{thebibliography\}.*?\\end\{thebibliography\}",
        lambda m: "\n" * m.group(0).count("\n"),
        text,
        flags=re.DOTALL,
    )


def load_claim_values() -> set[str]:
    claims = yaml.safe_load((ROOT / "claims.yaml").read_text())["claims"]
    return {c["value"].strip() for c in claims if "value" in c}


def is_distinctive(value: str) -> bool:
    """Short/round numbers (0-99, single-decimal-digit values like '0.1')
    collide coincidentally with unrelated claims far too often to treat an
    exact match as high-confidence evidence of drift (e.g. '100' matching
    some claim by chance while the text actually says 'Fortune 100 firm').
    Reserve the strict FAIL tier for values unlikely to collide by accident:
    thousands-separated numbers, 3+ digit integers, or 2+ decimal digits."""
    bare = value.replace(",", "").lstrip("-")
    if "," in value:
        return True
    if "." in bare:
        decimals = bare.split(".", 1)[1]
        return len(decimals) >= 2
    return len(bare) >= 3


def check_numbers(paper_path: Path) -> int:
    if not paper_path.exists():
        print(f"{FAIL}number-gate: file not found: {paper_path}")
        return 1

    raw_lines = paper_path.read_text().splitlines()
    cleaned = strip_bibliography(paper_path.read_text())
    cleaned = strip_comments(cleaned)
    cleaned = strip_layout_commands(cleaned)
    cleaned_lines = cleaned.splitlines()

    claim_values = load_claim_values()

    failures = 0
    warnings = 0
    for lineno, (raw, clean) in enumerate(zip(raw_lines, cleaned_lines), start=1):
        if "ORPHAN-OK" in raw:
            continue
        for m in NUMBER_RE.finditer(clean):
            val = m.group(0)
            if val in claim_values and is_distinctive(val):
                print(f"{FAIL}number-gate:{lineno}: bare '{val}' matches a "
                      f"claims.yaml value — use its \\macro instead")
                failures += 1
            elif val in claim_values:
                print(f"{WARN}number-gate:{lineno}: bare '{val}' matches a "
                      f"claims.yaml value, but is too short/round to flag with "
                      f"confidence (likely coincidental) — verify by hand")
                warnings += 1
            else:
                print(f"{WARN}number-gate:{lineno}: unregistered bare number "
                      f"'{val}' — verify it's not a drifted statistic, or "
                      f"suppress with '% ORPHAN-OK: <reason>'")
                warnings += 1

    print(f"\nnumber-gate: {failures} FAIL, {warnings} WARN "
          f"(scanned {paper_path.relative_to(ROOT.parent)})")
    print("Note: FAIL means an exact, distinctive value match to a tracked "
          "claim — still verify by hand, since two unrelated numbers can "
          "coincide. WARN is informational, not blocking.")
    return 1 if failures else 0


def main() -> int:
    args = sys.argv[1:]
    paper_path = PAPER_DEFAULT
    if args and args[0] == "--file":
        paper_path = Path(args[1])
    elif args:
        print(__doc__)
        return 2
    return check_numbers(paper_path)


if __name__ == "__main__":
    sys.exit(main())
