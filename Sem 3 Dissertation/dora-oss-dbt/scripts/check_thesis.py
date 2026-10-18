#!/usr/bin/env python3
"""Thesis verification harness. Externalized judgment — the checks decide, not vibes.

Usage: check_thesis.py {claims|build|notebook|all}

  claims   — verify claims.yaml values against analyses/*.csv (provenance check)
  build    — parse dissertation.log for undefined references/citations/missing files
  notebook — fail if analyses/dora_explorer.ipynb has cell outputs (run nb-clean)
  all      — everything above
"""
import csv
import json
import re
import statistics
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
OK, FAIL, WARN = "  ok ", "FAIL ", "warn "


def numeric(s: str):
    """Parse a claim value string to float, or None if not numeric."""
    t = re.sub(r"[+$\\%,\s]|\{|\}", "", str(s)).replace("−", "-").replace("$-$", "-")
    try:
        return float(t)
    except ValueError:
        return None


def decimals(s: str) -> int:
    m = re.search(r"\.(\d+)", str(s))
    return len(m.group(1)) if m else 0


def rows_matching(path: Path, where: dict | None):
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if not where or all(row.get(k, "").strip() == str(v) for k, v in where.items()):
                yield row


def check_claims() -> int:
    claims = yaml.safe_load((ROOT / "claims.yaml").read_text())["claims"]
    failures = 0
    checked = 0
    for c in claims:
        chk = c.get("check")
        if not chk:
            continue
        checked += 1
        path = ROOT / chk["file"]
        cid = c["id"]
        if not path.exists():
            print(f"{FAIL}{cid}: missing file {chk['file']}")
            failures += 1
            continue
        rows = list(rows_matching(path, chk.get("where")))
        expected = numeric(c["value"])
        if chk["type"] == "row_count":
            actual = len(rows)
            good = actual == int(expected)
        elif chk["type"] == "row_value":
            if len(rows) != 1:
                print(f"{FAIL}{cid}: filter matched {len(rows)} rows in {chk['file']}")
                failures += 1
                continue
            raw = numeric(rows[0][chk["col"]])
            actual = round(raw, decimals(c["value"]))
            good = abs(actual - expected) < 1e-9
        elif chk["type"] == "row_value_lt":
            # "value" is stated in text as "< X" (e.g. p<0.0001) because the
            # source CSV itself only carries decimals(value) digits of
            # precision -- too coarse for an equality check. Verify the raw
            # (unrounded) value is strictly below the stated bound instead.
            if len(rows) != 1:
                print(f"{FAIL}{cid}: filter matched {len(rows)} rows in {chk['file']}")
                failures += 1
                continue
            raw = numeric(rows[0][chk["col"]])
            actual = raw
            good = raw is not None and raw < expected
        elif chk["type"] == "agg":
            vals = [numeric(r[chk["col"]]) for r in rows if numeric(r[chk["col"]]) is not None]
            op = {"mean": statistics.mean, "median": statistics.median}[chk["op"]]
            actual = round(op(vals), chk.get("round", decimals(c["value"])))
            good = abs(actual - expected) < 1e-9
        else:
            print(f"{FAIL}{cid}: unknown check type {chk['type']}")
            failures += 1
            continue
        if good:
            print(f"{OK}{cid}: {c['value']}  ({chk['file']})")
        else:
            print(f"{FAIL}{cid}: claim says {c['value']}, data says {actual}  ({chk['file']})")
            failures += 1

    # Macros defined but never used in the .tex → likely a literal that should migrate
    # (optional: dissertation.tex isn't part of the replication package, since
    # that's the data pipeline's own provenance check, not a dissertation-only
    # concern — skip gracefully rather than crash when it's absent)
    dissertation_path = ROOT / "dissertation.tex"
    if dissertation_path.exists():
        tex = dissertation_path.read_text()
        unused = [c["macro"] for c in claims
                  if c.get("macro") and f"\\{c['macro']}" not in tex]
        if unused:
            print(f"{WARN}macros defined but unused in dissertation.tex "
                  f"(literals not yet migrated): {', '.join(unused)}")
    else:
        print(f"{WARN}dissertation.tex not found — skipping unused-macro check "
              f"(expected outside the full repo, e.g. in the replication package)")

    print(f"claims: {checked - failures}/{checked} verified"
          + (f" — {failures} FAILED" if failures else ""))
    return 1 if failures else 0


def check_build() -> int:
    log = ROOT / "dissertation.log"
    if not log.exists():
        print(f"{FAIL}build: dissertation.log not found — compile first (thesis-build)")
        return 1
    text = log.read_text(errors="replace")
    problems = []
    for pat, label in [
        (r"LaTeX Warning: Reference `([^']+)' .* undefined", "undefined reference"),
        (r"LaTeX Warning: Citation `([^']+)' .* undefined", "undefined citation"),
        (r"! LaTeX Error: File `([^']+)' not found", "missing file"),
        (r"LaTeX Error: Unknown float option", "float error"),
    ]:
        for m in re.finditer(pat, text):
            problems.append(f"{label}: {m.group(1)}")
    if re.search(r"LaTeX Warning: There were undefined references", text) and not problems:
        problems.append("undefined references (rerun latexmk for details)")
    if problems:
        for p in sorted(set(problems)):
            print(f"{FAIL}build: {p}")
        return 1
    n_over = len(re.findall(r"Overfull \\hbox", text))
    if n_over:
        print(f"{WARN}build: {n_over} overfull hboxes (cosmetic; tidy before submission)")
    print("  ok build: no undefined references, citations, or missing files")
    return 0


def check_notebook() -> int:
    nb_path = ROOT / "analyses" / "dora_explorer.ipynb"
    nb = json.loads(nb_path.read_text())
    dirty = sum(1 for cell in nb.get("cells", []) if cell.get("outputs"))
    if dirty:
        print(f"{FAIL}notebook: {dirty} cells have outputs — run `mise run nb-clean` "
              "before committing")
        return 1
    print("  ok notebook: no cell outputs")
    return 0


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    runners = {"claims": [check_claims], "build": [check_build],
               "notebook": [check_notebook],
               "all": [check_claims, check_build, check_notebook]}
    if mode not in runners:
        print(__doc__)
        return 2
    rc = 0
    for fn in runners[mode]:
        rc |= fn()
    if mode == "all":
        print("\nSession exit checklist: checks above green + PROGRESS.md updated "
              "+ commit with descriptive message.")
    return rc


if __name__ == "__main__":
    sys.exit(main())
