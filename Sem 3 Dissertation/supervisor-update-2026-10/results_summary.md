# Dissertation Results Summary — October 2026

**Candidate:** Aleksandr Petrunin (1251114137)
**Title:** Measuring DevOps Performance in Open-Source Software: A DORA Proxy Pipeline with an Interrupted Time Series Analysis of AI Tool Adoption
**Status:** ~90-page draft; data pipeline and full analysis complete. Prepared as a short orientation ahead of the full draft — see the attached PDF for complete detail, citations, and figures.

This note updates the preliminary results circulated earlier (the June "Research Proposal and Preliminary Analysis" brief), which predates the AI-adoption analysis entirely. RQ4 — the central empirical question — is now fully worked through five analytic designs.

---

## 1. Data and pipeline

- **341** GitHub repositories (grown from the proposed 300), six language ecosystems (Go, Java, JavaScript, Python, Rust, TypeScript), stratified sample.
- Reproducible pipeline: GitHub API → DuckDB → dbt → Python/Jupyter analysis, with an automated provenance registry (`claims.yaml`) tracing every number in the dissertation to the script and CSV that produced it, checked before every build.
- Four DORA metrics operationalised as monthly proxies: Deployment Frequency, Lead Time for Changes, Change Failure Rate, Mean Time to Restore — each with an explicit validity boundary (e.g. Deployment Frequency is blind to repositories that deploy continuously without tagging GitHub Releases; quantified and disclosed, not just noted).
- AI tool adoption detected via **44** observable channels (assistant config files, PR reviewer bots, commit co-authorship trailers): **181** repositories (**53.1%**) show at least one signal, manually validated at 82% precision on a stratified sample.

## 2. RQ1–RQ3: tier structure and predictors (descriptive)

- Gaussian Mixture Model clustering finds **weak tier structure** (Silhouette = 0.149): OSS DORA performance looks like a continuous spectrum, not the discrete Elite/High/Medium/Low bands the original DORA survey literature proposes.
- LASSO-penalised ordinal logistic regression: **release discipline** (whether and how regularly a project uses GitHub Releases) is the dominant predictor of composite performance tier (McFadden $R^2$ = 0.136) — not behavioural features like PR cycle time, and not raw project size.

## 3. RQ4: does AI tool adoption improve DORA metrics? (the central question)

Five analytic designs of increasing causal credibility were applied, and they disagree with each other in an informative way:

| Design | N | Headline finding |
|---|---|---|
| Cross-sectional (Mann-Whitney) | 341 | AI-signal repos rank significantly **higher** on Deployment Frequency ($p<.0001$) and composite performance ($p=.027$), significantly **worse** on Change Failure Rate ($p<.0001$) |
| Propensity-score matching (58 pairs) | 58 | All differences attenuate to non-significance **except** a nominal, uncorrected CFR gap ($p=.041$) |
| Rosenbaum sensitivity (matched-pairs test) | 58 | Even that one nominal CFR gap is **not significant** under the stricter test appropriate to paired data, at zero assumed hidden bias |
| Interrupted Time Series | 49 | **No significant level or slope change on any of the four dimensions.** Lead Time shows a positive, non-significant level-shift (+34.2 h, $p=.079$) |
| Two-way fixed-effects DiD (adds a genuine never-treated comparison group) | 341 | **Null on all four dimensions**; the Lead Time and CFR point estimates **reverse sign** relative to the ITS (Lead Time: $-31.0$ h) |
| Callaway–Sant'Anna heterogeneity-robust re-estimation (robust to staggered-adoption-timing bias) | 341 | Corroborates the null on three of four dimensions; **agrees with the TWFE, not the ITS**, on Lead Time's sign ($-47.2$ h); finds one nominal Change Failure Rate effect ($p=.033$) that does **not** survive the same multiple-testing correction ($\alpha=.0125$) used throughout |

**Central finding.** No causal design — at any level of methodological rigor — finds a robust effect of AI tool adoption on delivery performance. The cross-sectional associations that look real in isolation are substantially explained away once observable confounders and each repository's own trend are accounted for. Where a residual signal persists (Change Failure Rate), it is consistently nominal and has never survived the strictest applicable test across three independent checks (the matched-pairs test, the two-way fixed-effects design, and the heterogeneity-robust re-estimation). This dissociation between cross-sectional and causal evidence is treated as the dissertation's central methodological contribution, not a null result to explain away: cross-sectional and even matched comparisons of AI tool use in OSS are not a reliable guide to its causal effect on delivery performance.

Full detail — equations, standard-error treatment, placebo and threshold-sensitivity checks, event-study pre-trends tests, and the formal Minimum Detectable Effect for every design — is in the attached draft (Results §RQ4, H5 Adjudication, Discussion, and Conclusions).

## 4. What's genuinely still open

- **Internal verification:** automated (numbers vs. source data, citations vs. live DOI lookups, build integrity) — currently passing clean.
- **Independent examiner pass:** a second methodological review of Ch3–Ch6 has not yet been run since the last major rewrite.
- **Word count:** currently running long against the programme's stated 13,000–15,000-word target band, given how much substantive methodology has accumulated — open question of whether to trim or whether the target itself should flex given the added rigor. Would value your view here specifically.
- **Scope/depth checks** you flagged in your reply — DORA proxy validity, AI-signal interpretation, whether the five-design chain actually supports the conclusions drawn — are exactly what I'd like to walk through with you before anything is locked in further.
