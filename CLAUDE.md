# NUP MSc ISDI — repo instructions

Active work: **`Sem 3 Dissertation/`** — MSc dissertation "Measuring DevOps Performance
in Open-Source Software" (DORA proxy pipeline, N=341 repos + ITS analysis of AI tool
adoption). Everything else (`Sem 1/2 Assignments`, `foundation`, `research`, `digest`,
`artifact`, `latex-academic-refiner`) is archive — ignore unless explicitly asked.

## Read before working

1. `Sem 3 Dissertation/docs/PROGRESS.md` — current state, open items. Update it when done.
2. Task-specific, load on demand:
   - Writing/editing thesis text → `docs/REQUIREMENTS.md` (formatting/structure rules)
   - Reviewing quality → `docs/RUBRIC.md` (examiner criteria; separate session from writer)
   - "Why was it done this way?" → `docs/DECISIONS.md`
   - Pipeline/data/analysis work → `Sem 3 Dissertation/dora-oss-dbt/CLAUDE.md`
   - Plain-English summary / defense Q&A → `docs/DEFENSE_QA.md`
   - "What's next, what order" → `docs/ROADMAP.md` (phased 3-month plan, started 2026-10-06)
   - Conference-paper harness work → `docs/HARNESS_AUDIT.md` (what exists today) and
     `docs/HARNESS_PLAN.md` (proposed number/citation gates, adversarial review,
     replication package — proposal only as of 2026-10-06, not yet built)

## Hard constraints

1. **Never hand-edit a statistical number in prose.** Every headline number comes from
   `dora-oss-dbt/claims.yaml` (LaTeX macros in generated `claims.tex`). To change a
   number: re-run the analysis, update claims.yaml with provenance, regenerate.
2. **No invented citations, data, or names.** Supervisor/examiner names are placeholders
   until officially assigned. Plagiarism & unacknowledged AI-content policy is
   zero-tolerance (guide §3, REG.POL.01) — see REQUIREMENTS.md.
3. babel stays `[greek,english]` (last option = main language). Latin words inside the
   Greek Περίληψη need `\textlatin{}`. Greek abstract uses comma decimals — no claims
   macros there.
4. Never edit `claims.tex` or `docs/CLAIMS.md` by hand — both are generated from
   `claims.yaml` by `mise run thesis-gen`.
5. Strip notebook outputs before committing: `mise run nb-clean`.
6. Check the DuckDB write lock (`mise run lock`) before any ingest; ingest is
   idempotent/resumable — never wipe `data/warehouse.duckdb`.
7. Don't push or submit anything anywhere external without explicit ask.

## Definition of done (any thesis session)

`cd "Sem 3 Dissertation/dora-oss-dbt" && mise run thesis-done` passes
(= claims verified vs CSVs + PDF compiles with zero undefined refs/citations + notebook
clean) **and** PROGRESS.md session log updated. Compiling without errors is NOT done.
