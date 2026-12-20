# NUP Dissertation Requirements — distilled checklist

Source of truth: `../Dissertation Guide 2025-26.pdf` (committed). This file distils it
into checkable items. If this file and the PDF disagree, the PDF wins — fix this file.

Status legend: ✅ compliant · ⚠️ gap / needs decision · ❔ unverified

## Formatting (guide §19)

| Requirement | Guide says | Status |
|---|---|---|
| Font | Times New Roman or Arial, 11–12 pt, black | ✅ 12pt mathptmx (Times) |
| Line spacing | 1.5 for main text; single for long quotes, footnotes, appendices, bibliography | ✅ `\onehalfspacing`; ❔ bibliography spacing |
| Margins | top/bottom/right 2 cm, left 3.5 cm | ✅ geometry matches exactly |
| Pagination | Preliminary pages lowercase roman (i, ii, …); inside cover not numbered/not counted; main text arabic; page number bottom right | ✅ fixed 2026-09-06: roman now starts at the Copyright page (i) and runs consecutively through Validity/Declaration/Acknowledgments/Abstracts/ToC/LoF/LoT/Abbreviations (verified i–xi+ by direct PDF render); cover + inside cover remain unnumbered; Ch1 confirmed to start at arabic 1 |
| Tables | Numbered, caption ON TOP, title starts "Table" | ✅ captions on top |
| Figures | ALL images/graphs/diagrams called "Diagram", numbered, caption AT BOTTOM, source cited beneath if adapted | ⚠️ LaTeX default label is "Figure" — decide: rename via `\renewcommand{\figurename}{Diagram}` or keep Figure (common in CS; confirm with supervisor) |
| Lists | List of tables + list of diagrams/figures required | ✅ `\listoffigures`, `\listoftables` |
| Abbreviations table | Recommended (relieves repetition: DORA, OSS, ITS, PSM…) | ✅ verified 2026-09-06: present, alphabetised, 23 entries incl. DORA/OSS/ITS/PSM |
| Long quotes >40 words | New line, 1.2 cm left indent, page number cited | ❔ audit usage |

## Structure (guide §19, Appendix C)

Required order: Cover → Inside cover → Back of title page (copyright) → Validity page
(Examiners' Committee) → Declaration + signature → Summary in English AND Greek →
Acknowledgments (opt.) → Dedication (opt.) → ToC → List of diagrams → List of tables →
Chapters (Introduction, Literature Review, Methodology, Results, Discussion,
Conclusions incl. Limitations + Future Perspectives) → Bibliography → Appendices.

Status: ✅ all present in dissertation.tex (verify final page order matches exactly).

## Length and abstracts (guide §19)

- Body incl. footnotes + bibliography: **13,000–15,000 words** (programme may vary —
  confirm ISDI-specific count with Programme Director). ❌ measured 2026-09-07 (D-29):
  ≈11,570 words (chapters 11,017 + bibliography ≈550) — 1,400–3,400 words short.
  Needs a decision on which chapter(s) to expand with substantive content; not fixed
  by padding. See DECISIONS.md D-29, PROGRESS.md Open Item 2.
- Abstract (each language): **250–400 words**; **5–6 keywords**. ⚠️ Trimmed
  2026-12-20 (D-74) in response to CauSE'27 reviewer feedback: EN re-measured at
  398w via `texcount` (down from D-66's ≈501w) — now within the ceiling. GR
  restructured and trimmed in content but `texcount` still reports it over 400w
  (455w on the same method, down from 461w) — D-66 already flagged `texcount`'s
  Greek-word counting as unreliable (412–435w range for one fixed text), so this
  is read as a measurement-tool limitation around the `\textlatin{}` macro rather
  than confirmed non-compliance; a native-speaker or manual line count would be
  needed to close this out with confidence (DECISIONS.md D-74, Backlog.md).
  ~~✅ verified 2026-09-07 (D-29): EN ≈354w/6kw, GR ≈364w/6kw (keyword count trimmed
  7→6, dropped "GitHub API" from both languages).~~
  ~~❌ STALE 2026-12-18 (D-66): EN ≈501w, GR ≈412–435w, both over ceiling.~~
- Abstract must cover: objective, methodology, findings, conclusions. ✅
- Theoretical/literature sections must not exceed **1/3 of the paper**. ✅ verified
  2026-09-07 (D-29): Introduction + Literature Review = 2,164 / 11,567 words ≈ 19%,
  well under 1/3.

## Citations (guide Appendix B)

- APA (latest) or Harvard — programme/supervisor decides; currently natbib authoryear
  (APA-like). Confirm with supervisor.
- Reference list: international bibliography first, then Greek.
- Only cited sources appear in the list. Recent primary sources preferred.
- Guide expects use of **both Greek and international bibliography** — currently 0 Greek
  sources. ⚠️ decide with supervisor whether required for ISDI.

## Plagiarism & AI policy (guide §3) — HARD CONSTRAINTS

- Turnitin similarity: ≤15% acceptable (excl. bibliography); 15–25% reviewed; >25% zero.
- **One submission only** on Moodle — no resubmission after final deadline.
- Reuse of own prior submitted work: max 20%.
- **Unacknowledged AI-generated content is penalised like plagiarism** (zero, or
  resubmission capped at 64%; possible viva to verify understanding). AI assistance in
  this project must be handled per policy REG.POL.01 and disclosed as the supervisor
  directs. The student must fully understand and be able to defend every part.

## Evaluation (guide §16) — see RUBRIC.md

Document 90% + oral defence 10%. Both parts need ≥50/100 to pass.
**Grade 85–100 requires publication-ready work AND evidence of submission or imminent
submission to a peer-reviewed journal/conference** (draft, correspondence, supervisor
confirmation). → An outstanding grade has an external deliverable: a paper.

## Process (guide §§10–15)

- Supervisor must approve the plan (table of contents) before writing.
- Distance learning: 6 recorded tele-meetings; keep written notes of supervisor feedback
  (log them in PROGRESS.md).
- Submission: electronic only (Moodle), deadline in Academic Calendar, extensions only
  force majeure (2–10 days, documented).
- Ethics: bioethics approval applies to human-subject data (questionnaires etc.). This
  study uses only public GitHub artefact data — state this explicitly in Ethical
  Considerations (§3.8). ✅
