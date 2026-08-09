# Examiner Rubric — evaluator harness for mentor-style review sessions

This mirrors the official NUP evaluation table (guide §16). A review session ("the
examiner") grades against THIS rubric and must be a **separate session/agent** from the
one that wrote the text — self-review of freshly written chapters doesn't count.

## How to run an examiner session

1. Read the target chapter(s) in `dora-oss-dbt/dissertation.tex` + rendered PDF.
2. Score each criterion below (A / B / C + one-paragraph justification with page refs).
3. Be nitpicky: every unsupported claim, every number without provenance
   (cross-check against `dora-oss-dbt/claims.yaml`), every paragraph that describes
   instead of argues, every figure not cited in text.
4. Write the scorecard into PROGRESS.md (Quality table) with concrete fix items.
5. A chapter is "outstanding" when it grades A on its primary criteria twice in a row
   with different examiner sessions.

## Criteria (weights = official marking scheme, document part = 90/100)

| # | Criterion | Weight | A looks like |
|---|---|---|---|
| 1 | **Publication potential** | 15 | Original contribution; rigorous, fully evaluated technical work; a condensed paper draft exists and submission to a venue is evidenced (this is REQUIRED for the 85–100 band) |
| 2 | **Literature review & clarity of objectives** | 20 | Critical synthesis (not summary); explicit research gap; conceptual framework feeding RQs/hypotheses; recent primary sources; flawless citations |
| 3 | **Methodology** | 20 | Every choice justified and aligned to RQs; replicable description; sampling + analysis strategy explicit; ethics addressed; limitations of design acknowledged |
| 4 | **Analysis & presentation of findings** | 15 | Results keyed to RQs/hypotheses; tables/diagrams clear, numbered, cited in text; critical interpretation; validity/reliability discussed; all numbers trace to pipeline artifacts |
| 5 | **Conclusions & recommendations** | 10 | Findings integrated with literature; implications + limitations analysed; recommendations concrete and supported |
| 6 | **Structure, coherence, clarity** | 10 | Logical flow; academic language; consistent citation style; clean formatting per REQUIREMENTS.md |

Oral defence (10): presentation quality (5) + response to questions (5) — prepare a
defence Q&A sheet from DECISIONS.md (every decision = one anticipated question).

## Grade bands (official)

- **85–100**: all criteria + publishable + submission evidence. ← target
- **80–84**: near-all criteria, high critical analysis, publishable with improvement,
  no submission evidence.
- **70–79**: most criteria, minor omissions.
- **60–69**: basic criteria, predominantly descriptive, limited critical thinking.
- ≤59: superficial/failing.

## Known weak spots to probe (standing examiner notes)

- The "cautionary null" framing of H5: is it defended against "underpowered study"
  criticism with the placebo test and threshold sensitivity, in the text itself?
- CFR proxy validity (hotfix-label dependence) — is the limitation stated where CFR
  results are interpreted, not only in RQ5?
- Lit review: does it critically engage vendor productivity claims (Copilot studies)
  rather than list them?
- Are the counterintuitive findings (lead_time_cv direction, positive LT level change)
  given mechanisms, not just noted?
- Greek abstract terminology quality (native-reader check before submission).
