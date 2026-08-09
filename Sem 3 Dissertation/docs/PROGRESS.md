# Dissertation Progress — state of record

Update this file at the END of every working session (it is part of the definition of
done — `mise run thesis-done` reminds you). New sessions: read this first.

## Current status (2026-08-09)

Full 54-page draft compiles clean. Pipeline complete (ingest → dbt → detect → analyses,
N=341; ITS N=35). Front-matter Greek-glyph bug fixed (babel order, commit a7e8a6a).
Harness ecosystem established this date: claims registry, examiner rubric, guide
requirements checklist, decision log, verification tasks.

## Chapter quality board

Grades come ONLY from examiner sessions using docs/RUBRIC.md (A/B/C per criterion).
"—" = not yet examined. Target: every row A, twice, by different sessions.

| Chapter | Last examined | Grade | Top open fix |
|---|---|---|---|
| Front matter | 2026-08-09 (build check only) | — | pagination scheme vs guide (roman from validity page) |
| 1 Introduction | — | — | |
| 2 Literature Review | — | — | probe: critical engagement w/ vendor claims (RUBRIC known weak spots) |
| 3 Methodology | — | — | |
| 4 Data & Pipeline | — | — | |
| 5 Results | — | — | migrate remaining literals to claims macros |
| 6 Discussion | — | — | |
| 7 Conclusions | — | — | |
| Abstracts EN/GR | — | — | word counts (250–400); native-reader check for Greek |

## Open items (priority order)

1. **Placeholders**: Supervisor name, Examiners Committee names, approval date on
   validity page — blocked on university assignment. NEVER invent these.
2. **Guide compliance gaps** (see REQUIREMENTS.md ⚠️ rows): preliminary-page roman
   numbering; Figure-vs-"Diagram" naming; abbreviations table; word-count check;
   Greek bibliography question → ask supervisor.
3. **Claims macro migration**: abstract wired (2026-08-09); Results chapter still has
   literal numbers — migrate section by section, `mise run thesis-claims` after each.
4. **Publication path** (required for 85+ band): condense into a conference/journal
   paper draft. Candidate venues to discuss with supervisor (MSR, ESEM, EMSE, ICSME).
5. Examiner sessions for all chapters (see quality board).

## Supervisor feedback log

No supervisor feedback received yet (supervisor not yet assigned/engaged).
Until then, mentor-style agentic reviews via RUBRIC.md stand in. When real feedback
arrives, log it here verbatim with date; real supervisor feedback OVERRIDES rubric
opinions on conflict.

| Date | Channel | Feedback | Action taken |
|---|---|---|---|
| | | | |

## Session log (newest first)

- **2026-08-09** — Fixed front-matter Greek-glyph rendering (babel main-language bug),
  `\textlatin{}` wraps in Περίληψη, inside-cover overflow, "Economies"→"Economics"
  (a7e8a6a). Built harness ecosystem: CLAUDE.md ×2, claims.yaml + gen/check scripts,
  REQUIREMENTS/RUBRIC/DECISIONS/PROGRESS docs, mise thesis-* tasks; wired claims
  macros into English abstract.
