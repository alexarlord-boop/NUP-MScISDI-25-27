> **Archived 2026-11-28 (D-59).** Every gap this audit identified (citation gate,
> anonymization gate, number gate, replication package, double-blind hygiene) is
> now built and in daily use (`scripts/check_citations.py`,
> `scripts/check_paper_numbers.py`, `scripts/check_anonymization.py`, the
> `package-replication` skill). `docs/HARNESS_PLAN.md` already self-tracks
> BUILT/open status per item correctly, so this one-time gap analysis is kept
> only as historical reference, not an active document.

# Harness audit — what exists today

Read-only audit, 2026-10-06. No content, numbers, or findings were touched to
produce this. Scope: the actual Claude Code harness for this repo — CLAUDE.md
files, `.claude/`, mise tasks, and the verification scripts they call.

## TL;DR

There is no agentic harness here — no `.claude/agents/`, `.claude/commands/`,
`.claude/skills/`, or hooks. What exists is a **prose-plus-script discipline**:
two `CLAUDE.md` files state hard rules, one YAML file (`claims.yaml`) is the
single source of truth for every number, one Python script
(`check_thesis.py`) verifies claims against source CSVs and checks the LaTeX
build log, and one Markdown file (`DECISIONS.md`) is an append-only log of
every methodological choice with its own ID (D-01 … D-41). It has been
exercised hard — 41 logged rounds — and it works well for what it was built
for: catching a wrong number or a reintroduced inconsistency across a
single, slowly-evolving LaTeX document. It was never built for citation
integrity, adversarial review, anonymization, or artifact packaging, because
a thesis has none of those requirements. Phase 2 proposes closing those gaps
by extending the same pattern (a provenance registry + a script that fails
loudly), not by inventing a parallel system.

One unrelated finding, noted for completeness: `.github/agents/*.agent.md`
(mentor, architect, problem-scout, drafter, innovator, tech-scout,
digital-innovator) exist at the repo root. These are a different tool's
format (not Claude Code's `.claude/agents/`), generic/non-thesis-specific,
and nothing observed in this session's extensive work on this project uses
them. Treated as out of scope — flag to the user if they turn out to matter.

## The map

```mermaid
flowchart TB
    subgraph SRC["Source of truth"]
        CY["claims.yaml<br/>(969 lines, ~104 claims,<br/>49 machine-checked)"]
        DL["DECISIONS.md<br/>(167KB, D-01..D-41,<br/>append-only)"]
    end

    subgraph DATA["Data pipeline (dora-oss-dbt/)"]
        GH["GitHub API"] --> WH["warehouse.duckdb<br/>(gitignored, 32MB)"]
        WH -- "dbt run" --> MARTS["marts/*.sql<br/>(dora proxies, ITS panel,<br/>AI adoption, predictors)"]
        MARTS --> NB["dora_explorer.ipynb"]
        NB -- "mise notebook-execute" --> CSV["analyses/*.csv + *.png"]
    end

    CSV -. "check_thesis.py claims<br/>verifies against" .-> CY
    CY -- "gen_claims.py" --> CTEX["claims.tex<br/>(LaTeX \\newcommand macros)"]
    CY -- "gen_claims.py" --> CMD["docs/CLAIMS.md<br/>(human-readable)"]

    CTEX --> DISS["dissertation.tex<br/>(80pp, 7 chapters + 6 appendices)"]
    CTEX --> PAPER["paper-draft/main.tex<br/>(IEEE, 4pp)"]
    CTEX --> DECK["defense-deck/main.tex<br/>(Beamer, 28 slides)"]

    DISS -- "latexmk" --> PDF["dissertation.pdf"]
    PDF -. "check_thesis.py build<br/>parses .log for" .-> UNDEF["undefined refs/\ncitations/files"]

    BIB["\\bibitem{} x35<br/>(hand-typed IN dissertation.tex,<br/>no .bib file, no DOI/URL field)"] -.-> DISS

    DL -. "documents every fix that<br/>changed a claims.yaml value" .-> CY
    PROG["PROGRESS.md<br/>(104KB, session log)"]
    ROAD["ROADMAP.md<br/>(phased plan)"]

    style CY fill:#2d5,stroke:#333
    style DL fill:#2d5,stroke:#333
    style BIB fill:#d52,stroke:#333
```

## Component table

| Component | What it is | What it does | Verified by | Gap for a paper |
|---|---|---|---|---|
| `claims.yaml` | 969-line YAML registry, ~104 entries | Every headline number's value, provenance, and (for 49 of them) a machine-checkable rule against a source CSV | `check_thesis.py claims` | None for numbers it covers — but it only covers numbers someone remembered to register. D-41 (this session) found a hand-typed appendix table that drifted silently for weeks because it was never added here. |
| `gen_claims.py` | Codegen script | `claims.yaml` → `claims.tex` (LaTeX macros) + `docs/CLAIMS.md` | Run is idempotent; output is diffed implicitly by `git diff` | Fine as-is; a paper needs the same macros, just a shorter list |
| `check_thesis.py` | One Python file, 4 functions | `claims`: value-vs-CSV check. `build`: regex-parses `dissertation.log` for undefined refs/citations/missing files. `notebook`: fails if the `.ipynb` has unstripped outputs | `mise run thesis-claims` / `thesis-build` / `thesis-done` | `build`'s citation check only confirms every `\cite{key}` resolves to *some* `\bibitem{key}` — it has no idea whether that `\bibitem` is a real, correctly-attributed source. Zero fabrication protection. |
| Bibliography | 35 `\bibitem` entries hand-typed directly inside `dissertation.tex`, `apalike` style | Renders a reference list | Nothing — not even a `.bib` file exists to point a tool at | This is the single biggest gap for a venue submission. No DOI/URL is stored anywhere for any of the 35 sources. |
| `DECISIONS.md` | 167KB append-only log, entries D-01–D-41 | Records *why* every methodological choice and every number-changing fix happened, with before/after values | Human-read only; nothing machine-checks that a `claims.yaml` change has a matching D-NN entry | Works well; a paper-scoped version should probably start a fresh D-numbering or a clearly delimited section, not fold 41 thesis-specific entries into a paper's own history |
| `PROGRESS.md` / `ROADMAP.md` | Session log / phased task list | Human state-tracking across sessions | None (by design — it's memory, not a gate) | Fine as-is |
| `mise.toml` | Task runner config, 2 files (root pipeline tasks + thesis tasks) | `ingest` → `classify` → `dbt` → `detect` → `notebook-execute` → `thesis-gen` → `thesis-build` → `thesis-done` | N/A (orchestration layer) | No single task reproduces the pipeline from a fresh clone without a human first (a) getting a `GITHUB_TOKEN`, (b) running `mise run setup`, (c) running the full pipeline in the right order, which takes real wall-clock time (GitHub API rate limits). No documented "one command, N minutes, verified output" path — the thing AE tracks specifically score. |
| `.claude/settings.local.json` | Permission allowlist | Lets specific `Bash`/`WebFetch` invocations run without a prompt each time | N/A | Not a verification mechanism; just reduces friction. Several entries are narrowly scoped to exact commands already run (e.g. one-off `gs` page-render commands) — fine, but shows this file has been hand-edited reactively rather than designed. |
| `.claude/` agents/commands/skills | — | — | — | **Don't exist.** Every "harness" action in this project to date (the D-01…D-41 rounds) has been a human-directed Claude Code session following CLAUDE.md's prose instructions, not an automated agent/command/hook pipeline. |

## What it was built for vs. what a paper needs

| Need | Thesis (what exists) | Conference paper (what's missing) |
|---|---|---|
| Every number traces to source | ✅ `claims.yaml` + `check_thesis.py claims` | Reusable as-is; paper just needs a filtered/derived view |
| Build doesn't silently break | ✅ `check_thesis.py build` (undefined refs/citations/files) | Reusable as-is |
| Decision history | ✅ `DECISIONS.md`, 41 entries | Reusable as a pattern; needs its own paper-scoped log |
| Citation integrity | ❌ nothing checks a `\bibitem` is real or correctly cited | **New**: citation gate |
| Adversarial review before submission | ❌ nothing | **New**: reviewer-simulation agent |
| Page-limit-aware compression | ❌ only a *word-count floor/ceiling* check exists, for the dissertation's own 13–15k target, not a venue page template | **New**: scope/compression pass |
| Staggered-adoption-robust causal estimate | ❌ confirmed: `mart_its_dataset.sql` + dissertation.tex §3.x implement a single pooled segmented-regression coefficient (β₂ level, β₃ slope) via repo fixed effects only — no cohort-time or calendar-time heterogeneity term, no Callaway–Sant'Anna/Sun–Abraham/event-study-with-relative-time-dummies alternative computed | **New analysis** (not just tooling) — see HARNESS_PLAN.md item 4b |
| Adopter-detection validity | ⚠️ disclosed as a limitation (observability gap, differential coverage) but never manually audited against ground truth beyond the original 25-repo `validate_gt.py` sample used for the *detection algorithm's* precision, not specifically for *adoption-date* precision | **New analysis**: adoption-date audit |
| Minimum detectable effect | ⚠️ disclosed qualitatively ("detects d≈0.45–0.5") but not as a formal, reportable MDE statistic tied to the paper's actual N | **New**: formal power/MDE statement |
| Double-blind anonymization | ❌ nothing — author name, university, and self-identifying commit history are all over the repo and the text | **New**: anonymization gate |
| Artifact-evaluation packaging | ⚠️ warehouse.duckdb is small (32MB) and gitignored but never packaged; no documented fresh-clone reproduce path | **New**: replication package + reproduce script |
| AI-use disclosure | ❌ doesn't exist anywhere, despite this entire project having been built through extensive Claude Code sessions | **New**: disclosure statement, venue-policy-dependent |

See `HARNESS_PLAN.md` for the proposed design against each gap.
