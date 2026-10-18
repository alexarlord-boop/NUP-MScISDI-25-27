#!/usr/bin/env python3
"""Double-blind anonymization gate. Every submission to CauSE/ICSE/EASE uses
double-anonymous review -- no submission may reveal its authors' identities.
Checks for leaks in three places reviewers (and tools) actually look:

Usage: check_anonymization.py [--pdf PATH] [--tex PATH]

The authoritative check is the COMPILED PDF'S ACTUAL TEXT, not the LaTeX
source — main.tex uses an \\ifattributed/\\else toggle (see its preamble) so
the same source file contains both the real and the anonymized author
block; a naive source grep would flag the inactive \\else branch's
placeholder text as if it rendered, which it doesn't. Build the PDF with
whichever toggle state you intend to check, then run this script:

  1. Compiled PDF text (extracted via pypdf): author name, university,
     self-identifying phrases (denylist below, case-insensitive). This is
     the FAIL-tier check — it reflects exactly what a reviewer would see.
  2. Compiled PDF metadata: /Author, /Subject, /Keywords can leak identity
     even when the visible, typeset author block is blanked -- pdflatex/
     hyperref sometimes pull these from \\author{} or the OS username.
     /Creator, /Producer, /CreationDate are left alone (generic tool
     fingerprint and a timestamp, not identity).
  3. LaTeX source scan (WARN-tier, informational only): flags denylist
     hits anywhere in main.tex regardless of which \\if branch they're in,
     since a source-bundle submission (if ever required) or a future edit
     moving text between branches could still matter. Never fails the gate
     by itself — only the compiled-PDF text does that.

This does NOT check self-citation phrasing ("as we previously showed") --
that needs human judgment about which citations are actually the authors'
own prior work; grep can flag candidate phrases but can't resolve this on
its own. See the WARN-tier phrases below for what it does flag.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEX_DEFAULT = ROOT.parent / "paper-draft" / "main.tex"
PDF_DEFAULT = ROOT.parent / "paper-draft" / "main.pdf"
OK, FAIL, WARN = "  ok ", "FAIL ", "warn "

# Hard denylist: these strings, found in the COMPILED-visible part of the
# .tex (i.e. outside \iffalse/comment-only regions we can't easily detect,
# so we check everywhere and let a human adjudicate comment-only hits),
# are name/institution-identifying.
DENYLIST = [
    "Aleksandr Petrunin",
    "Petrunin",
    "Neapolis University",
    "NUP Pafos",
]

# Softer, phrase-level patterns worth a human look -- not identity leaks by
# themselves, but the kind of self-identifying academic-provenance detail
# that ties an anonymous submission back to a specific, googleable thesis.
SOFT_PATTERNS = [
    (r"\bdissertation\b", "references 'dissertation' -- ties this paper to a specific, likely-identifiable thesis"),
    (r"\bMSc\b", "references a specific degree programme"),
    (r"\bsupervisor\b", "references a supervisor relationship"),
    (r"\bthesis\b", "references 'thesis' -- same concern as 'dissertation'"),
]

# /Creator is deliberately excluded: hyperref/pdflatex populate it with a
# generic tool fingerprint ("LaTeX with hyperref") identical for every user
# of this toolchain, not personal information. /Producer and /CreationDate
# are similarly generic (TeX engine version, a timestamp) and excluded too.
# /Title is also excluded: the paper's title is public information shown on
# the submission system regardless of PDF metadata -- populating it is good
# hygiene, not a leak, so it isn't flagged either way.
PDF_LEAK_FIELDS = ["/Author", "/Subject", "/Keywords"]


def check_tex(tex_path: Path) -> int:
    """Informational only — never fails the gate. A line-by-line scan of
    raw LaTeX source can't tell an active \\ifattributed branch from the
    inactive \\else branch, so a hit here means "worth a human glance,"
    not "this leaks." The authoritative check is check_pdf_text below."""
    if not tex_path.exists():
        print(f"{FAIL}anon-gate: file not found: {tex_path}")
        return 1
    hits = 0
    lines = tex_path.read_text().splitlines()

    for lineno, line in enumerate(lines, start=1):
        is_comment = line.lstrip().startswith("%")
        scope = "comment only" if is_comment else "source text"
        for needle in DENYLIST:
            if needle.lower() in line.lower():
                print(f"{WARN}anon-gate:{lineno}: '{needle}' found in source ({scope})")
                hits += 1
        for pattern, reason in SOFT_PATTERNS:
            if re.search(pattern, line, re.IGNORECASE):
                print(f"{WARN}anon-gate:{lineno}: {reason} ({scope})")
                hits += 1

    text = tex_path.read_text()
    if "\\attributedtrue" in text and "\\attributedfalse" not in text:
        print(f"{WARN}anon-gate: \\attributedtrue set with no \\attributedfalse "
              f"fallback nearby -- double-check which branch this builds")
        hits += 1

    print(f"\nanon-gate (source scan, informational): {hits} candidate phrase(s)")
    return 0  # never fails the gate — see check_pdf_text for the real check


def check_pdf_text(pdf_path: Path) -> int:
    """The authoritative check: scans the COMPILED PDF's actual extracted
    text, which is exactly what a reviewer sees — immune to the
    \\ifattributed branch-confusion that makes check_tex unreliable."""
    if not pdf_path.exists():
        print(f"{WARN}anon-gate: PDF not found at {pdf_path}, skipping text check "
              f"(build it first)")
        return 0
    try:
        from pypdf import PdfReader
    except ImportError:
        print(f"{WARN}anon-gate: pypdf not available, skipping PDF text check")
        return 0

    reader = PdfReader(str(pdf_path))
    failures = 0
    for pageno, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        for needle in DENYLIST:
            if needle.lower() in text.lower():
                print(f"{FAIL}anon-gate: page {pageno}: '{needle}' found in "
                      f"compiled PDF text — this IS what a reviewer sees")
                failures += 1
        for pattern, reason in SOFT_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                print(f"{FAIL}anon-gate: page {pageno}: {reason} "
                      f"(found in compiled PDF text)")
                failures += 1

    print(f"\nanon-gate (compiled PDF text): {failures} FAIL")
    return 1 if failures else 0


def check_pdf(pdf_path: Path) -> int:
    if not pdf_path.exists():
        print(f"{WARN}anon-gate: PDF not found at {pdf_path}, skipping metadata check "
              f"(build it first)")
        return 0
    try:
        from pypdf import PdfReader
    except ImportError:
        print(f"{WARN}anon-gate: pypdf not available, skipping PDF metadata check")
        return 0

    reader = PdfReader(str(pdf_path))
    meta = reader.metadata or {}
    failures = 0
    for field in PDF_LEAK_FIELDS:
        value = meta.get(field, "")
        if value:
            print(f"{FAIL}anon-gate: PDF metadata {field}='{value}' — possible identity leak")
            failures += 1
        else:
            print(f"{OK}anon-gate: PDF metadata {field} is empty")

    print(f"\nanon-gate (PDF metadata): {failures} FAIL")
    return 1 if failures else 0


def main() -> int:
    args = sys.argv[1:]
    tex_path, pdf_path = TEX_DEFAULT, PDF_DEFAULT
    i = 0
    while i < len(args):
        if args[i] == "--tex":
            tex_path = Path(args[i + 1]); i += 2
        elif args[i] == "--pdf":
            pdf_path = Path(args[i + 1]); i += 2
        else:
            print(__doc__)
            return 2
    rc = check_tex(tex_path)          # informational only, never fails
    rc |= check_pdf_text(pdf_path)    # authoritative: what reviewers see
    rc |= check_pdf(pdf_path)         # metadata leak check
    return rc


if __name__ == "__main__":
    sys.exit(main())
