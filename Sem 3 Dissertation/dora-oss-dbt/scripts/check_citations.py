#!/usr/bin/env python3
"""Citation integrity gate. Every \\bibitem in the paper must resolve to a
real, verified source — no fabricated, unlocatable, or misattributed
references. This project already had one of each slip past human review
once (PROGRESS.md, 2026-08-09 examiner session); this gate exists so that
can't happen silently again.

Usage: check_citations.py [--online] [--file PATH]

Offline (default):
  - every \\bibitem{key} in the paper has a matching citations.yaml entry
  - every citations.yaml entry has status=verified and a non-empty
    identifier (doi/arxiv/url)
  - anything else is a FAIL: [VERIFY] needed before submission

--online:
  - DOIs are checked against the Crossref API (api.crossref.org/works/<doi>),
    not the publisher page directly — publishers (ACM, IEEE, Oxford
    Academic, etc.) routinely return HTTP 403 to anonymous scripts even for
    a perfectly live DOI, which would make the gate cry wolf on every
    run. Crossref's API is built for exactly this kind of programmatic
    check and isn't bot-walled.
  - arXiv IDs and plain URLs are fetched directly and checked for HTTP 200.
  - This is a liveness check only — it does NOT re-confirm the
    title/author match a human already verified; re-run the verification
    work itself (not just this flag) if a source's content may have
    changed.
"""
import re
import sys
import urllib.request
import urllib.error
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PAPER_DEFAULT = ROOT.parent / "paper-draft" / "main.tex"
CITATIONS_PATH = ROOT / "citations.yaml"
OK, FAIL, WARN = "  ok ", "FAIL ", "warn "

BIBITEM_RE = re.compile(r"\\bibitem\{([^}]+)\}")


def extract_bibitem_keys(paper_path: Path) -> list[str]:
    text = paper_path.read_text()
    return BIBITEM_RE.findall(text)


def load_citations() -> dict[str, dict]:
    if not CITATIONS_PATH.exists():
        return {}
    data = yaml.safe_load(CITATIONS_PATH.read_text()) or {}
    return {c["key"]: c for c in data.get("citations", []) if "key" in c}


def check_offline(paper_path: Path) -> int:
    keys = extract_bibitem_keys(paper_path)
    registry = load_citations()
    failures = 0

    for key in keys:
        entry = registry.get(key)
        if entry is None:
            print(f"{FAIL}citation-gate: {key} has no citations.yaml entry "
                  f"— [VERIFY] before submission")
            failures += 1
            continue
        status = entry.get("status")
        identifier = entry.get("identifier", "").strip()
        if status != "verified":
            print(f"{FAIL}citation-gate: {key} status='{status}' "
                  f"(expected 'verified') — [VERIFY] before submission")
            failures += 1
            continue
        if not identifier:
            print(f"{FAIL}citation-gate: {key} is marked verified but has "
                  f"no identifier (doi/arxiv/url) — [VERIFY]")
            failures += 1
            continue
        print(f"{OK}citation-gate: {key} verified "
              f"({entry.get('identifier_type', '?')}: {identifier})")

    registry_only = set(registry) - set(keys)
    if registry_only:
        print(f"{WARN}citation-gate: citations.yaml has entries not cited in "
              f"the paper (stale?): {', '.join(sorted(registry_only))}")

    print(f"\ncitation-gate (offline): {len(keys) - failures}/{len(keys)} "
          f"verified" + (f" — {failures} FAILED" if failures else ""))
    return 1 if failures else 0


def resolve_url(identifier_type: str, identifier: str) -> str:
    if identifier_type == "doi":
        # Query Crossref's API, not the publisher page directly — ACM, IEEE,
        # Oxford Academic etc. routinely return HTTP 403 to anonymous
        # scripts even for a perfectly live DOI, which would make this
        # check cry wolf on every run. Crossref's API is built for exactly
        # this and isn't bot-walled.
        doi = identifier.removeprefix("https://doi.org/")
        return f"https://api.crossref.org/works/{doi}"
    if identifier_type == "arxiv":
        arxiv_id = identifier.removeprefix("arXiv:").removeprefix("arxiv:")
        return f"https://arxiv.org/abs/{arxiv_id}"
    return identifier


def check_online(paper_path: Path) -> int:
    keys = extract_bibitem_keys(paper_path)
    registry = load_citations()
    failures = 0

    for key in keys:
        entry = registry.get(key)
        if entry is None or entry.get("status") != "verified":
            continue  # already reported by offline pass
        id_type = entry.get("identifier_type", "url")
        identifier = entry.get("identifier", "").strip()
        if not identifier:
            continue
        if id_type == "url" and not identifier.startswith("http"):
            # e.g. a book's ISBN, registered as identifier_type=url for lack
            # of a better category — no universal live-check for this
            # without a dedicated API (WorldCat/OpenLibrary); skip rather
            # than report a misleading failure.
            print(f"{WARN}citation-gate: {key} ({identifier}) — not a "
                  f"fetchable URL, skipped in online check")
            continue
        url = resolve_url(id_type, identifier)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "citation-gate/1.0"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                code = resp.status
        except urllib.error.HTTPError as e:
            code = e.code
        except Exception as exc:
            print(f"{FAIL}citation-gate: {key} ({url}) — request failed: {exc}")
            failures += 1
            continue
        if code >= 400:
            print(f"{FAIL}citation-gate: {key} ({url}) — HTTP {code}, no "
                  f"longer resolves")
            failures += 1
        else:
            print(f"{OK}citation-gate: {key} ({url}) — HTTP {code}")

    print(f"\ncitation-gate (online liveness): {failures} broken link(s)")
    return 1 if failures else 0


def main() -> int:
    args = sys.argv[1:]
    online = "--online" in args
    args = [a for a in args if a != "--online"]
    paper_path = PAPER_DEFAULT
    if args and args[0] == "--file":
        paper_path = Path(args[1])
    elif args:
        print(__doc__)
        return 2

    if not paper_path.exists():
        print(f"{FAIL}citation-gate: file not found: {paper_path}")
        return 1

    rc = check_offline(paper_path)
    if online:
        rc |= check_online(paper_path)
    return rc


if __name__ == "__main__":
    sys.exit(main())
