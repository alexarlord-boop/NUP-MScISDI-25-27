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
| 1 Introduction | 2026-08-09 (partial, w/ Ch2) | B on #6 | "Six hypotheses" vs five listed (line ~443); H1/H2/H4 lack lit grounding |
| 2 Literature Review | 2026-08-09 examiner #1 | **C** on #2 · B on #6 · B on #1 | mandatory fixes 1–6 APPLIED 2026-08-11; coverage additions (item 7) + mechanical pass (item 8) pending; then re-examine |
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

## Examiner Report 1 — Literature Review (2026-08-09, separate examiner agent)

Verdict: argumentative skeleton grades A (every section extracts its gap); the
**citation layer caps criterion #2 at C** and is defense-lethal until repaired.

Mandatory fixes (full detail in the report; verified replacements included):
1. `bernardo2018` — NOT FOUND as cited (entry + in-text claim invented). Replace with
   real Bernardo, da Costa & Kulesza, MSR 2018 (CI adoption vs PR delivery time).
2. `wagner2019` — NOT FOUND; in-text ("test automation") contradicts own bib title
   ("code reviews"). Replace ITS-in-SE exemplar with Zhao et al., ASE 2017 (RDD).
3. Peng et al. + GitHub blog = the SAME experiment (95 devs, 55.8%); text presents
   them as two studies and invents "243 developers". De-duplicate.
4. `sanchez2023` — real work, fabricated co-authors/venue. Correct to arXiv:2304.14790
   (bonus: it argues DORA doesn't transfer to OSS as-is → closest prior to RQ1).
5. "Octoverse 73%" figure is NOT in Octoverse 2024 — misattributed (likely
   StackOverflow 2024's 76%). **Propagates to DECISIONS D-07 + Results/Discussion.**
6. `rahman2013` and `thongtanunam2017` — real papers, wrong descriptions (Rahman is
   process-vs-code metrics, NOT language/defect-density; Thongtanunam has no PSM).
7. Missing 2024–25 independent literature: METR RCT (arXiv:2507.09089, 19% slowdown
   for experienced OSS devs — directly supports our +LT level shift!), Ziegler CACM
   2024, Cui et al. field experiments, Stuart 2010 (PSM), GitClear 2024 report.
   Repositions gap claim as "first repository-level DORA-metric evidence".
8. Mechanical: \citep→\citet for ~12 narrative citations ("Rahman and Devanbu
   (Rahman & Devanbu, 2013)" duplication); "Six hypotheses"→five (or restore H6);
   verify DORA 2023 Elite LT threshold ("<1 day", text says "<1 hour").

## Supervisor feedback log

No supervisor feedback received yet (supervisor not yet assigned/engaged).
Until then, mentor-style agentic reviews via RUBRIC.md stand in. When real feedback
arrives, log it here verbatim with date; real supervisor feedback OVERRIDES rubric
opinions on conflict.

| Date | Channel | Feedback | Action taken |
|---|---|---|---|
| | | | |

## Session log (newest first)

- **2026-08-15** — Coverage additions + mechanical pass (Examiner Report 1 items 7–8).
  All four new refs verified at source before citing (arXiv, Crossref DOI, primary PDF,
  GitClear page; Cui title/date differed from examiner's version — again). §2.4 now
  brackets vendor evidence with independent 2024–25 studies: Cui et al. +26.1%
  (4,867 devs, enterprise), Ziegler CACM (perception), METR RCT −19% (16 experienced
  OSS maintainers, 246 issues — closest population to ours, supports +LT shift),
  GitClear churn (grey lit, consistent w/ CFR finding). Gap claim repositioned to
  "first repository-level DORA-metric evidence". Mechanical: all 13 narrative
  \citep→\citet; "Six hypotheses"→Five; DORA-2023 Elite thresholds corrected against
  report p.12 (LT < one day, not one hour). Build + claims 21/21 green. 55 pp.
  Next: examiner session #2 (re-examination).

- **2026-08-11** — Fix session for Examiner Report 1, mandatory fixes 1–6 applied.
  Every replacement reference independently re-verified (arXiv/dblp/Semantic
  Scholar/SO survey) before use — the examiner's own page numbers for Bernardo were
  wrong (131–141, not 355–365), vindicating the re-verify rule. Changes: bernardo2018
  → real MSR 2018 CI/delivery-time study (its PR-volume mechanism directly anticipates
  our +LT shift; now said in §2.2); wagner2019 deleted → zhao2017 (ASE 2017, RDD);
  Peng/GitHub de-duplicated (one experiment, 95 devs, 55.8%; "243 developers" removed);
  sanchez2023 corrected to arXiv:2304.14790 and promoted to "closest prior work to RQ1"
  (same anchor repos!); Octoverse-73% replaced with SO-2024 62%/76% in Intro §1.1,
  §2.4, Results §AI-detection, Discussion §limitations + DECISIONS D-07; thongtanunam
  PSM misattribution removed → stuart2010 methods anchor. Bib: −2 entries
  (octoverse, thongtanunam), +2 (stackoverflow2024, stuart2010). thesis-claims 21/21,
  build clean. Still open from Report 1: coverage additions (METR RCT, Ziegler, Cui,
  GitClear), mechanical pass (\citep→\citet, "six hypotheses", DORA-2023 threshold).

- **2026-08-09 (b)** — Examiner session #1 (Literature Review): C/B/B. Citation
  integrity audit found 2 unlocatable references, 1 fabricated bib entry, 3
  misattributed findings, 1 double-counted study, 1 misattributed statistic that
  propagates into D-07 and Results. 10 ordered fixes + 8 verified coverage additions
  recorded above. Fix session pending.

- **2026-08-09** — Fixed front-matter Greek-glyph rendering (babel main-language bug),
  `\textlatin{}` wraps in Περίληψη, inside-cover overflow, "Economies"→"Economics"
  (a7e8a6a). Built harness ecosystem: CLAUDE.md ×2, claims.yaml + gen/check scripts,
  REQUIREMENTS/RUBRIC/DECISIONS/PROGRESS docs, mise thesis-* tasks; wired claims
  macros into English abstract.
