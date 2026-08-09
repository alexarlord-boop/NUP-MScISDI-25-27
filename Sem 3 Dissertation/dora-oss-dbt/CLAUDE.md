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
