# dora-oss-dbt — pipeline + thesis build

DORA-metrics pipeline (GitHub API → DuckDB `data/warehouse.duckdb` → dbt marts →
`analyses/` CSVs+PNGs → `dissertation.tex`). Root CLAUDE.md has the hard constraints.

## Commands (mise, run from this directory)

Data flow: `mise run ingest` → `classify` → `dbt` → `detect` (or `pipeline` for all).
Inspection: `db-counts` (row counts), `lock` (DuckDB write-lock holder).
Analysis: notebook `analyses/dora_explorer.ipynb` (`mise run notebook`); results land
as CSVs/PNGs in `analyses/` and are referenced by the .tex and by claims.yaml.

Thesis:
- `mise run thesis-gen` — claims.yaml → claims.tex (macros) + ../docs/CLAIMS.md
- `mise run thesis-claims` — verify claims.yaml values against analyses/*.csv
- `mise run thesis-build` — gen + latexmk + fail on undefined refs/citations
- `mise run thesis-done` — all of the above + notebook-outputs check (session exit gate)
- `mise run test` — pytest + dbt schema tests (see Testing below)

## Dependencies: which file to install from

- `requirements.txt` — loose minimum versions, for everyday installs.
- `requirements-lock.txt` — exact `pip freeze` snapshot of the `.venv` that
  produced the current paper/dissertation numbers (D-60, 2026-11-28).
  `pip install -r requirements-lock.txt` for an exact reproduction of a past
  result; re-freeze (`.venv/bin/python -m pip freeze > requirements-lock.txt`)
  whenever a dependency bump is deliberate, not as routine maintenance.

## Writing discipline

`scripts/check_prose_density.py` (diagnostic, not wired into `thesis-done` —
run manually) scans dissertation.tex for stock academic filler (hedges like
"it is important to note that", wordy constructions like "in order to",
vague quantifiers like "a number of") the same mechanical way the other
gates catch citation/number/anonymization problems — a denylist with
concrete rewrites, plus softer patterns worth a human glance. Run it before
assuming a word-count overshoot is "fluff" to cut: as of D-62 it found
near-zero filler (0.06 hits/1,000 words) in a 32k-word scan, meaning this
dissertation's overshoot is genuine scope (the RQ1-RQ5 robustness battery),
not padding — the fix there is a scope decision, not a style pass. Re-run it
after any large prose addition (new chapter, revision-response rewrite) to
catch filler creeping in before it does, not after.

## Testing

Deliberately small and high-signal, not full coverage — `tests/` holds pytest
regression tests targeting the exact defect class D-56 surfaced (a computed
statistic silently never checked anywhere): `check_thesis.py`'s `numeric()`
parser's known bracket-string limitation, and `compute_its_slope_significance.py`'s
output shape/anchor value. dbt schema tests (`models/sources.yml`) cover
not_null/unique/relationships on the join keys and columns the paper's claims
actually depend on, not every column. `mise run test` runs both; mise's own
Python toolchain is broken in this environment (see root CLAUDE.md) so the
task shells to `.venv/bin/python`/`.venv/bin/dbt` directly, same as every
other task here.

## Results → text protocol

When an analysis changes any headline number:
1. Re-run the notebook section / script that produces it; refresh the CSV/PNG.
2. Update the value in `claims.yaml` (same entry, same id; note provenance).
3. `mise run thesis-gen` — prose using macros updates itself; grep the .tex for stale
   literals of the old value (Greek abstract holds comma-decimal literals — update
   manually there).
4. `mise run thesis-claims && mise run thesis-build`.

## Layout facts

- `claims.tex` and `../docs/CLAIMS.md` are GENERATED — never hand-edit.
- `dissertation.tex` figure paths point at `analyses/*.png`; logo at `../../shared/`.
- LaTeX toolchain: latexmk + pdflatex, natbib authoryear. Build artefacts (.aux etc.)
  stay untracked.
- `scripts/` has one-off patch scripts from past ingest fixes (patch_*.py) — historical,
  don't reuse without reading them first.
- Extended ITS ingest window (2021–2026) coexists with the primary 2023–24 DORA window
  in the same warehouse — window choice lives in the queries, not separate DBs.
