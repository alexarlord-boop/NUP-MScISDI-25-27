# Thesis Proposal: DORA Metrics at Scale — Empirical Delivery Performance Patterns in Open-Source Software

**Programme:** MSc in Information Systems and Digital Innovation — Neapolis University Pafos  
**Candidate:** Aleksandr Petrunin  
**Proposed Title:** Measuring Software Delivery Performance in Open-Source Systems: An Empirical Study of DORA Metric Proxies Across 150 GitHub Repositories Using a dbt Analytical Pipeline  
**Date:** June 5, 2026 | **Status:** Proposal v0.1  
**Research Paradigm:** Post-positivism, Deductive-Quantitative, Archival  
**Human Participants:** None — entirely public archival data

---

## 1. Background and Motivation

Forsgren, Humble, and Kim (2018) established the four DORA metrics in *Accelerate* as the empirical foundation for measuring software delivery performance: Deployment Frequency, Lead Time for Changes, Change Failure Rate, and Time to Restore Service. The research — replicated across six years of the State of DevOps Report and more than 32,000 survey respondents — identified four performance clusters (Elite, High, Medium, Low) and demonstrated that Elite performers achieve 182× more deployments, 2,604× faster recovery, and 7× lower change failure rates than Low performers. The causal link to business outcomes (profitability, market share, customer satisfaction) is the most rigorously established finding in software engineering management research.

The problem is that DORA data is survey-based. Survey respondents self-report their team's performance tier. This introduces known biases: social desirability, recency effects, and sampling bias toward respondents who care enough about DevOps to complete a survey. The *Accelerate* findings are broadly accepted, but the mechanism — which specific, observable structural practices discriminate Elite from Low performers — has not been tested on objective, longitudinal behavioral data at scale.

GitHub event data makes that test possible. Millions of public repositories emit timestamped behavioral signals: pull request open and merge times, commit-to-deploy latency (via release events), issue-to-fix cycle times, revert commit frequency. These signals are imperfect proxies for the DORA metrics — no public repository exposes a direct "deployment" event in the strict sense. But they are objective, reproducible, and available at scale. The methodological contribution of this thesis is precisely the operationalisation: mapping the conceptual DORA metrics to observable GitHub event proxies with explicit validity arguments, applying them to 150 repositories, and reporting what the data actually shows.

**The empirical questions nobody has answered from behavioral data:**

- Do Pull Request cycle time and deployment frequency correlate, or are they independent dimensions of performance?
- Is the DORA Elite cluster boundary visible in behavioral data, or does the distribution show continuous variation with no natural break?
- Does repository age, ecosystem (language), or team size predict performance tier — or does practice (review depth, test failure patterns, revert rate) dominate?
- Is first-response time to issues the strongest single predictor of overall delivery performance, as practitioner experience suggests?

These questions have practitioner relevance — engineering managers make staffing, process, and tooling decisions based on DORA benchmarks — but they are unanswered from behavioral evidence.

---

## 2. Research Questions

**RQ1 (Operationalisation):** How can the four DORA metrics be operationalised as reproducible, computable proxies from public GitHub event data, and what are the validity boundaries of each proxy?

**RQ2 (Distribution):** What is the empirical distribution of DORA proxy scores across a sample of 150 active open-source repositories, and does the four-tier Elite/High/Medium/Low cluster structure identified in survey research manifest in behavioral data?

**RQ3 (Predictors):** Which repository structural properties — size, age, contributor count, language ecosystem — and behavioral metrics — PR review depth, revert rate, issue response time, CI failure rate — independently predict DORA performance tier in multivariate analysis?

**RQ4 (Boundary):** Where do GitHub-based DORA proxies break down as validity arguments, and what is the minimum observable data requirement for a repository to produce reliable metric estimates?

---

## 3. Research Philosophy and Design

| Dimension | Choice | Justification |
|---|---|---|
| **Ontology** | Critical Realism | Software delivery performance exists as a real property of a development team's practice; GitHub events are observable traces of that practice |
| **Epistemology** | Post-positivism | The study hypothesizes relationships between measurable behavioral signals and performance tiers; statistical tests adjudicate the claims |
| **Methodology** | Archival quantitative study | No human participants; all data is public behavioral records from GitHub |
| **Strategy** | Descriptive + explanatory | RQ2 is descriptive (what is the distribution?); RQ3 is explanatory (what predicts it?) |
| **Analysis** | Clustering + multivariate regression | K-means / Gaussian mixture model for tier detection; logistic regression for predictor identification |

**No Design Science framing.** The thesis makes empirical claims about observable phenomena — it does not construct an artifact as the primary contribution. The dbt project is infrastructure, not the subject of study. This is a cleaner epistemological position than DSR for an archival quantitative study.

---

## 4. DORA Proxy Operationalisation

This is the most consequential methodological contribution of the thesis. Each proxy requires an explicit validity argument — what it measures, what it misses, and under what conditions it degrades.

### 4.1 Deployment Frequency

**Conceptual definition:** How often an organisation successfully releases to production.

**GitHub proxy:** Release event frequency — count of `ReleaseEvent` (published, not pre-release) per calendar month per repository.

**Secondary proxy (where releases are sparse):** Default branch merge frequency — count of PRs merged to `main`/`master` per month, as a proxy for "shippable increment delivered."

**Validity boundary:** Repositories that deploy continuously via CI but do not tag GitHub releases will be undercounted. This is flagged and filtered: repositories with zero releases and >50 merged PRs/month are classified as "CI-deploy" and handled as a subgroup.

### 4.2 Lead Time for Changes

**Conceptual definition:** Time from code committed to that code running in production.

**GitHub proxy:** PR cycle time — median elapsed time from first commit in a PR to merge into the default branch.

**Validity argument:** PR merge is the closest observable event to "code entering the deployment pipeline." Post-merge CI/CD time is not observable from GitHub events for most repositories. The proxy therefore measures the human-controlled portion of lead time (review + iteration) rather than the automated deployment portion. This distinction is explicitly stated in the thesis as a validity boundary, not hidden.

### 4.3 Change Failure Rate

**Conceptual definition:** Percentage of deployments causing a failure in production.

**GitHub proxy:** Revert commit rate — proportion of commits to the default branch that are revert commits (identifiable by `Revert "..."` commit message prefix) per month.

**Secondary proxy:** Hotfix PR rate — PRs merged to the default branch with labels `hotfix`, `fix`, `bug` within 24 hours of a release event.

**Validity boundary:** Not all reverts are production failures; some are development-time corrections. Conversely, not all production failures result in reverts. The proxy captures a lower bound on failure rate and is treated as an ordinal indicator rather than an absolute percentage.

### 4.4 Time to Restore Service

**Conceptual definition:** How long it takes to recover from a failure in production.

**GitHub proxy:** Bug issue resolution time — median elapsed time from `bug`-labelled issue opened to issue closed, for issues opened within 48 hours of a release event.

**Validity boundary:** This is the weakest proxy. Not all repositories use GitHub Issues for incident tracking; many teams use PagerDuty, Jira, or Slack. Repositories with fewer than 10 qualifying incidents in the observation window are excluded from RQ3 analysis for this metric.

---

## 5. Data Collection

### 5.1 Source

**GH Archive** (gharchive.org): complete event stream for all public GitHub repositories from 2011 to present, available as hourly NDJSON files. BigQuery public dataset provides free SQL access (1 TB/month free tier). Estimated data volume for the 2022–2024 window across 150 repositories: 5–10 million events.

**GitHub REST API**: supplementary metadata — repository language, star count, contributor count, creation date, default branch name — for the sampled repositories.

### 5.2 Repository sampling

**Inclusion criteria:**

| Criterion | Value | Rationale |
|---|---|---|
| Minimum stars | ≥500 | Filters toy/abandoned projects |
| Minimum age | ≥3 years (created before 2022) | Ensures longitudinal stability |
| Minimum merged PRs | ≥200 in 2022–2024 window | Ensures sufficient event density for metric estimation |
| Active maintenance | Last commit within 6 months of June 2026 | Ensures ongoing practice, not archive |
| Release discipline | ≥5 GitHub releases in 2022–2024 | Required for Deployment Frequency proxy |

**Stratified sampling by ecosystem:**

| Ecosystem | Repositories | Rationale |
|---|---|---|
| Python (data/ML libraries) | 30 | High volume, diverse team sizes |
| TypeScript (frontend frameworks) | 30 | Fast-moving ecosystem, CI-heavy |
| Rust (systems/infra) | 25 | Known for rigorous review culture |
| Go (cloud/backend) | 25 | Enterprise-adjacent, DORA-relevant context |
| Java (enterprise) | 20 | Traditional delivery model, slower cadence |
| Mixed/Other | 20 | Buffer for coverage |
| **Total** | **150** | |

**Ethical considerations:** All repositories are public under open-source licences. No personal data is collected — contributor identities are pseudonymised at ingestion (SHA-256 hash of login); only aggregated per-repository metrics enter the analysis layer. No GDPR implications.

---

## 6. The dbt Analytical Pipeline

dbt is the correct tool here — not the subject of the thesis, but the right infrastructure for it. The analysis requires a multi-layer transformation from raw GitHub JSON events to clean analytical metrics. That is exactly what dbt's staging → intermediate → marts architecture was designed for. Using notebooks instead would produce the same epistemological fragility that dbt avoids — and the pipeline needs to run reproducibly as the thesis artifact.

### 6.1 Stack

| Component | Technology |
|---|---|
| Raw data store | DuckDB (local) or BigQuery (free tier) |
| Transformation layer | dbt Core |
| Analysis layer | Python (pandas, scipy, sklearn) consuming dbt mart tables |
| Visualisation | matplotlib / seaborn |
| Orchestration | dbt CLI — no orchestrator needed at this scale |

### 6.2 Model layer structure

```
models/
├── staging/
│   ├── stg_push_events.sql          -- commits to default branch
│   ├── stg_pull_request_events.sql  -- PR open, review, merge events
│   ├── stg_release_events.sql       -- published releases
│   ├── stg_issues_events.sql        -- issue open/close/label events
│   └── stg_repositories.sql        -- repo metadata from API
│
├── intermediate/
│   ├── int_pr_lifecycle.sql         -- per-PR: opened_at, first_review_at, merged_at, cycle_hours
│   ├── int_release_cadence.sql      -- per-repo per-month: release count, days_between_releases
│   ├── int_revert_commits.sql       -- per-repo per-month: revert commit count, revert rate
│   ├── int_bug_resolution.sql       -- per-repo: bug issue open→close times, filtered to post-release
│   └── int_contributor_cohorts.sql  -- contributor tenure classification (new/returning/core)
│
└── marts/
    ├── mart_dora_proxies.sql        -- per-repo per-month: all 4 DORA proxy scores, normalised
    ├── mart_repo_profile.sql        -- per-repo: structural properties (age, size, language, team_size)
    ├── mart_performance_index.sql   -- per-repo: composite score, performance tier classification
    └── mart_predictor_features.sql  -- wide feature table for regression analysis (RQ3)
```

### 6.3 Tests and documentation

Every model carries `not_null`, `unique`, and `relationships` tests in `schema.yml`. Every column in the mart layer has a written description. `dbt build` must pass at 100% before any analysis is run — this is the reproducibility guarantee. The dbt docs site (auto-generated) serves as the data dictionary for the thesis appendix.

---

## 7. Analysis Plan

### 7.1 RQ2 — Distribution analysis

1. Compute DORA proxy scores for all 150 repositories across the 36-month observation window
2. Aggregate to per-repository medians for each of the four proxies
3. Normalise each proxy to a [0, 1] scale (log-transform Deployment Frequency and Lead Time, which are right-skewed)
4. Apply Gaussian Mixture Model (k=2,3,4) to the four-dimensional proxy space; select k by BIC
5. Compare cluster structure to the Elite/High/Medium/Low four-tier model from *Accelerate*
6. Report: does a four-tier structure emerge from behavioral data, or does the data suggest a different clustering?

### 7.2 RQ3 — Predictor analysis

**Dependent variable:** Performance tier (from RQ2 clustering, treated as ordinal)

**Independent variables (candidate predictors):**

*Structural (from `mart_repo_profile`):*
- Repository age (months)
- Total contributor count in observation window
- Median team size (active contributors per month)
- Primary language ecosystem

*Behavioral (from `mart_predictor_features`):*
- Median PR review cycle time (hours)
- PR review comment density (comments per PR)
- Revert rate (reverts per 100 commits)
- CI check failure rate (where visible via check_run events)
- First response time to bug issues (hours)
- Contributor churn rate (% new contributors per quarter)
- PR size (median lines changed)

**Method:** Ordinal logistic regression with stepwise variable selection. Report odds ratios, 95% confidence intervals, and variance inflation factors (multicollinearity check). Secondary: random forest feature importance as a non-parametric cross-check.

### 7.3 RQ4 — Validity boundary analysis

For each proxy, identify the minimum data density (events per month) at which the metric estimate stabilises — defined as <5% change in score when window is extended by 3 months. Report as a minimum observable data requirement recommendation for practitioners applying these proxies to their own repositories.

---

## 8. Honest Feasibility Assessment

### What is straightforward

- GH Archive data is well-documented, well-structured JSON — the staging models are mechanical
- PR cycle time and release frequency computation are solved problems — dbt intermediate models are standard SQL window functions
- 150 repositories fit in DuckDB on a laptop with room to spare
- The analysis layer (clustering + regression) is undergraduate-level statistics — no novel algorithms

### What requires care

| Challenge | Mitigation |
|---|---|
| Revert commit identification is noisy | Use strict regex pattern `^Revert "` plus manual spot-check of 50 cases; report false positive rate estimate |
| CI failure rate proxy is incomplete (not all repos use GitHub Actions) | Use as optional predictor; flag missing-data repositories |
| Some repositories use trunk-based development with no PRs | Exclude from Lead Time analysis; report as subgroup |
| Bug resolution proxy requires issue labeling discipline | Filter to repos with ≥10% of issues carrying labels; sensitivity analysis on this threshold |

### Timeline risk

The highest-risk phase is data collection (Weeks 3–4) — GH Archive data volume can surprise. Mitigation: start with 30 repositories for piloting, scale to 150 only after pipeline is validated. If 150 proves too slow on DuckDB, reduce to 100 — still statistically sufficient.

---

## 9. Expected Findings (Falsifiable Hypotheses)

These are stated in advance as falsifiable predictions — a post-positivist requirement. The thesis reports whether the data confirms or refutes them, not just whether it confirms them.

**H1:** Repositories in the Rust and Go ecosystems will show statistically higher Deployment Frequency scores than Java repositories (expected from community practice norms).

**H2:** PR review cycle time will be the single strongest behavioral predictor of overall performance tier (expected from practitioner experience and Forsgren et al.'s qualitative findings).

**H3:** A four-tier cluster structure will emerge from behavioral data, consistent with the *Accelerate* survey model.

**H4:** Team size (contributor count) will have weaker predictive power than behavioral metrics, controlling for repository age (expected: practice drives performance, not headcount).

If H3 is refuted — if the data shows a continuous distribution with no natural tier breaks — that is itself a significant finding: it suggests the tier model is a survey artifact rather than a behavioral reality.

---

## 10. Chapter Structure

| Chapter | Title | Content |
|---|---|---|
| 1 | Introduction | DORA metrics, survey data limitations, behavioral data opportunity, contribution overview |
| 2 | Literature Review | *Accelerate* and DORA (Forsgren et al.); mining software repositories (MSR) field; prior GitHub analytics studies; software delivery performance predictors; dbt as analytical infrastructure |
| 3 | Research Design | Post-positivist archival strategy; DORA proxy operationalisation (the main methodological contribution); sampling strategy; ethical considerations |
| 4 | Data Pipeline | dbt project architecture; GH Archive ingestion; model layer design; test strategy; validity boundary analysis (RQ4) |
| 5 | Descriptive Results | DORA proxy score distributions; RQ2 clustering results; comparison to *Accelerate* four-tier model |
| 6 | Predictor Analysis | RQ3 regression results; feature importance; which structural and behavioral factors drive tier membership |
| 7 | Discussion | H1–H4 adjudication; proxy validity boundaries; implications for practitioners; limitations |
| 8 | Conclusion | Empirical contributions, recommendations for teams adopting GitHub-based DORA proxies, future work |

---

## 11. Timeline (June – August 2026)

| Week | Milestone |
|---|---|
| 1–2 | Literature review: *Accelerate*, MSR field, prior GitHub analytics studies; finalise proxy operationalisation for all 4 metrics |
| 3 | Repository sampling: apply inclusion criteria via GitHub API; produce final list of 150 repos |
| 4 | Data collection: GH Archive download/BigQuery export for sampled repos; load into DuckDB |
| 5 | Staging layer: `stg_*` models; validate event counts against expected ranges |
| 6 | Intermediate layer: PR lifecycle, release cadence, revert commits, bug resolution models |
| 7 | Marts layer: `mart_dora_proxies`, `mart_repo_profile`, `mart_performance_index` |
| 8 | Validity boundary analysis (RQ4); spot-check proxy accuracy on 10 repos manually |
| 9 | RQ2 analysis: distribution plots, GMM clustering, comparison to *Accelerate* tiers |
| 10 | RQ3 analysis: predictor feature engineering, logistic regression, random forest cross-check |
| 11 | Write Chapters 1–3 |
| 12 | Write Chapters 4–5 |
| 13 | Write Chapters 6–7 |
| 14 | Write Chapter 8; revisions |
| 15 | Internal review with supervisor |
| 16 | Final submission |

---

## 12. Deliverables

| Deliverable | Description |
|---|---|
| Thesis document | ~15,000–18,000 words across 8 chapters |
| `dora-oss-dbt` GitHub repository | Full dbt project; documented, tested, reproducible from `dbt build` |
| `dbt docs` site | Auto-generated data catalog with all 4 DORA proxy definitions and lineage graph |
| Reproducible analysis scripts | Python notebooks (analysis layer only) consuming dbt mart tables; parameterised for reuse |
| DORA proxy dataset | CSV of per-repository DORA proxy scores for 150 repositories — publishable as a standalone dataset |

The published dataset is an independent contribution: it is the first publicly available behavioral DORA proxy dataset, which other researchers can extend or reanalyse.

---

## 13. Key References (Indicative)

- Forsgren, N., Humble, J., & Kim, G. (2018). *Accelerate: The Science of Lean Software and DevOps*. IT Revolution Press.
- Google Cloud / DORA. (2023). *State of DevOps Report 2023*. Google.
- Gousios, G., & Spinellis, D. (2012). GHTorrent: GitHub's data from a firehose. *MSR 2012*.
- Kalliamvakou, E., et al. (2014). The promises and perils of mining GitHub. *MSR 2014*. [Critical baseline for GitHub proxy validity]
- Dyer, R., et al. (2013). Boa: A language and infrastructure for analyzing ultra-large-scale software repositories. *ICSE 2013*.
- Vasilescu, B., et al. (2015). Quality and productivity outcomes relating to continuous integration in GitHub. *FSE 2015*. [Direct precedent for behavioral delivery metrics]
- Guzman, E., et al. (2014). Sentiment analysis of commit comments in GitHub. *MSR 2014*.
- Zimmermann, T., & Nagappan, N. (2008). Predicting defects using network analysis on dependency graphs. *ICSE 2008*. [Methodology precedent for graph-based behavioral predictors]
- GH Archive. (2026). GitHub event data archive. https://www.gharchive.org
- dbt Labs. (2026). dbt Core documentation. https://docs.getdbt.com
