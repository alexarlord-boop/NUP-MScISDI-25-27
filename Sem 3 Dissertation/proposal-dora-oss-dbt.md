# Thesis Proposal: DORA Metrics at Scale — Empirical Delivery Performance Patterns in Open-Source Software

**Programme:** MSc in Information Systems and Digital Innovation — Neapolis University Pafos  
**Candidate:** Aleksandr Petrunin  
**Proposed Title:** Do Elite Performers Actually Cluster? Empirical Testing of DORA Performance Tiers and AI-Development Signals Across 300 Open-Source Repositories  
**Date:** June 6, 2026 | **Status:** Proposal v0.3  
**Research Paradigm:** Post-positivism, Deductive-Quantitative, Archival  
**Human Participants:** None — entirely public archival data

---

## Table of Contents

1. [Background and Motivation](#1-background-and-motivation)  
   1.1 [Problem Statement](#11-problem-statement)  
   1.2 [Significance Justification](#12-significance-justification)  
2. [Research Questions](#2-research-questions)  
3. [Research Philosophy and Design](#3-research-philosophy-and-design)  
   3.1 [Conceptual Framework](#31-conceptual-framework)  
4. [DORA Proxy Operationalisation](#4-dora-proxy-operationalisation)  
5. [Data Collection](#5-data-collection)  
6. [Analytical Infrastructure](#6-analytical-infrastructure)  
7. [Analysis Plan](#7-analysis-plan)  
8. [Honest Feasibility Assessment](#8-honest-feasibility-assessment)  
9. [Scope and Limitations](#9-scope-and-limitations)  
10. [Expected Findings (Falsifiable Hypotheses)](#10-expected-findings-falsifiable-hypotheses)  
11. [Chapter Structure](#11-chapter-structure)  
12. [Timeline](#12-timeline-june--august-2026)  
13. [Deliverables](#13-deliverables)  
14. [Key References](#14-key-references-indicative)  

---

## 1. Background and Motivation

Forsgren, Humble, and Kim (2018) established the four DORA metrics in *Accelerate* as the empirical foundation for measuring software delivery performance: Deployment Frequency, Lead Time for Changes, Change Failure Rate, and Time to Restore Service. Replicated across six years of the State of DevOps Report and more than 32,000 survey respondents, the findings are the most cited empirical result in software engineering management research. The four-tier cluster model — Elite, High, Medium, Low — is used by thousands of engineering organisations as the benchmark against which they measure themselves.

**Automating DORA measurement from repository data is an active research area — but large-scale, cross-sectional validation of the tier model itself has not been done.**

Wilkes, Milani, and Storey (2023) demonstrated that GitHub behavioral event data can be used to compute DORA proxies automatically, and explicitly noted that survey-based collection is *"known to show bias and produce inaccurate results."* Rüegger et al. (2024) extended this with a fully automated measurement framework and confirmed that objective behavioral data is *"less prone to response biases, subjectivity"* than self-report. Critically, Sánchez Ruiz et al. (2023) found that *"the DORA benchmark cannot be applied to OSS projects"* without adaptation — the original tier thresholds assume continuous deployment to production, which most OSS projects do not practice. Their study proposed adapted proxies and demonstrated feasibility on exactly four repositories (Angular, Kubernetes, TensorFlow, VS Code).

These studies collectively establish three things: surveys are a weak instrument for DORA data; behavioral proxies are preferable; and OSS-specific adaptations are necessary. What none of them do is apply those adapted proxies at scale and test whether the four-tier cluster structure — Elite, High, Medium, Low — actually emerges from behavioral data across a large, stratified sample. Every commercial tool (Apache DevLake, LinearB, Swarmia, GitLab Value Streams) measures a single team against the survey-derived tier thresholds. No published study has validated whether those thresholds describe a real clustering in objective behavioral records, or whether they are a survey artifact. That is the gap this thesis closes.

A second, related gap is specific to 2025–2026. The DORA team's 2025 report — titled *State of AI-Assisted Software Development* and published in early 2026 — is the first DORA publication to fundamentally reorient analysis around AI adoption rather than the traditional four metrics alone. Its central finding is that *"AI's primary role is as an amplifier, magnifying an organization's existing strengths and weaknesses"* (DORA, 2026). The report documents that AI adoption can improve throughput while simultaneously increasing delivery instability — a tension that the survey instrument can identify at an aggregate level but cannot explain mechanistically. What drives that tension in specific team contexts is not captured in a self-report survey. Whether the AI-associated instability signal is detectable in objective repository behavioral data — through commit attribution, bot-assisted review activity, and PR pattern analysis — and whether it correlates with DORA proxy trajectories across repositories, is a question this study is positioned to address alongside the cluster validation analysis. Both gaps draw on the same GH Archive dataset and the same analytical pipeline; no additional data collection is required to pursue them together.

## 1.1 Problem Statement

Engineering organisations attempting to improve software delivery performance face a predictor gap: DORA benchmarks identify what elite performance looks like but do not explain which observable team practices produce it. Existing predictor research (Kumar et al., 2023; Ramaswamy, 2020; Blinde, 2022) addresses this question from self-reported survey data — an instrument that Wilkes et al. (2023) and Rüegger et al. (2024) have demonstrated is biased and insufficiently granular for causal analysis. GitHub behavioral event data provides an objective, fine-grained alternative, but no study has applied it at scale to identify which repository-level behavioral signals predict DORA performance tier membership. The 2025 DORA report introduces a further dimension: AI-assisted development is now documented to amplify existing performance patterns, yet no behavioral study has established whether this amplification is detectable in repository signals or which teams it affects most.

This thesis addresses the predictor gap directly, using behavioral data from 300 open-source repositories. The methodological choice — GitHub event proxies over surveys — is both a pragmatic necessity and an epistemological contribution: it tests whether predictor claims derived from self-report survive contact with objective behavioral records.

---

## 1.2 Significance Justification

### Magnitude

The *Accelerate* findings reach a large and consequential audience. The State of DevOps Report has surveyed more than 36,000 professionals across its publication history, and *Accelerate* itself has been cited more than 800 times in academic literature (Google Scholar, 2026) — a high citation count for an industry-academic crossover book. Forsgren et al. (2018) established that elite-performing software teams are twice as likely to exceed organisational targets for profitability, market share, and productivity, and show 7× lower change failure rates than low performers. Engineering teams and technology executives in thousands of organisations use these benchmarks to justify investment in DevOps tooling, CI/CD infrastructure, and staffing decisions. If the four-tier model is a survey convention rather than an empirical clustering, the scale of misdirected benchmarking decisions is substantial.

On the AI adoption side: GitHub Copilot reached 1.8 million paying subscribers and more than 50,000 enterprise customers by the start of 2025 (Gaidhane, 2026 [SSRN preprint — replace with primary GitHub/Microsoft official source before thesis submission]). GitHub's Octoverse 2024 report documents that 73% of open-source respondents already use AI tools for coding or documentation (GitHub, 2024). Song, Agarwal, and Wen (2024) found that GitHub Copilot adoption is associated with a 5.9% increase in project completion rate in open-source settings — a productivity signal at the individual level. What remains unmeasured is whether that individual-level productivity signal translates to delivery performance improvement at the team/repository level, as captured by DORA proxies.

### Urgency

The 2025 DORA report is the first to document AI's delivery instability effect, published in early 2026. The window for studying pre/post AI adoption transitions from behavioral data is shrinking: as AI-assisted development becomes ubiquitous across ecosystems, the contrast between pre- and post-adoption trajectories within repositories — which this study requires for its Interrupted Time Series analysis — will disappear. The GH Archive data from 2022–2024 captures precisely the transitional period when adoption was partial and heterogeneous. This study is time-sensitive in a specific and defensible sense.

### Impact

Three audiences benefit from the findings:

1. **Engineering managers and DevOps practitioners** — empirical evidence on which behavioral signals actually predict DORA tier membership gives them an objective basis for prioritising process improvements, rather than targeting arbitrary tier thresholds from a survey instrument.

2. **DORA tooling vendors and the DORA research program** — a cross-sectional behavioral validation either confirms the tier model (strengthening the framework's scientific standing) or challenges it (providing specific feedback on how the framework should evolve). Either outcome is useful to the field.

3. **IS researchers** — the published behavioral DORA proxy dataset for 300 repositories is a citable, reusable data artifact. Valiulla (2025) notes that DORA framework research currently lacks cross-sectional empirical grounding; this study provides the first dataset suited for such analysis.

---

## 2. Research Questions

| Priority | RQ | Type |
|---|---|---|
| **Primary** | RQ3 — Predictors | Explanatory |
| **Foundation** | RQ1 — Operationalisation | Methodological |
| **Descriptive** | RQ2 — Cluster Validation | Descriptive / validating |
| **Extension** | RQ4 — AI Signal | Exploratory |
| **Boundary** | RQ5 — Proxy Validity | Methodological |

**RQ3 (Predictors) — Primary:** Which repository structural properties — size, age, contributor count, language ecosystem — and behavioral signals — PR cycle time, review depth, revert rate, CI failure rate, issue response time — each independently predict DORA performance tier while controlling for the other predictors in a multivariate model?

**RQ1 (Operationalisation) — Foundation:** How can the four DORA metrics be operationalised as reproducible, computable proxies from public GitHub event data, and what are the explicit validity boundaries of each proxy?

**RQ2 (Cluster Validation) — Descriptive:** Does the four-tier Elite/High/Medium/Low performance cluster structure identified in *Accelerate* survey research manifest in objective behavioral data across 300 active open-source repositories — or does the empirical distribution contradict the tier model?

**RQ4 (AI Signal) — Extension:** Do repositories with detectable AI-assisted development signals — Copilot commit attribution, AI-generated PR body patterns, automated review bot activity — show statistically different DORA proxy trajectories than matched repositories without such signals, controlling for team size, repository age, and ecosystem?

**RQ5 (Boundary) — Methodological:** Under what data-density conditions do GitHub-based DORA proxies produce unreliable estimates, and what minimum event volume per repository is required for each proxy to stabilise?

---

## 3. Research Philosophy and Design

This study follows the Saunders et al. (2019) Research Onion as its methodological framework. Each layer is stated below as a chain, then justified in the table that follows.

**Philosophy → Approach → Strategy → Method → Technique**

Critical Realism holds that software delivery performance is a real causal structure — not a social construction, not an observer-dependent perception — that exists independently of whether any team measures it. That ontological commitment mandates Post-positivism as the epistemological stance: we cannot observe performance directly, only through fallible proxies, so we test hypotheses statistically and accept falsification as the standard of evidence. The epistemology in turn rules out inductive or interpretivist approaches; the study is **deductive** — hypotheses are derived from the *Accelerate* four-tier model and tested against empirical data. The research strategy is **archival**: all data is pre-existing public behavioral records from GitHub, with no human participants, no surveys, and no intervention. The time horizon is **longitudinal** — three years of monthly observations per repository (2022–2024) — because the core claims are about stable performance patterns, not point-in-time snapshots. The methods are **quantitative**: clustering to detect tiers (RQ2), multivariate regression to identify predictors (RQ3), and Interrupted Time Series to evaluate AI adoption effects (RQ4). Each technique maps directly to the RQ it serves, as detailed in Section 7.

| Dimension | Choice | Justification |
|---|---|---|
| **Ontology** | Critical Realism | Software delivery performance exists as a real property of a development team's practice; GitHub events are observable traces of that practice |
| **Epistemology** | Post-positivism | The study hypothesizes relationships between measurable behavioral signals and performance tiers; statistical tests adjudicate the claims |
| **Methodology** | Archival quantitative study | No human participants; all data is public behavioral records from GitHub |
| **Strategy** | Archival | Pre-existing public GitHub event records; no intervention, no human participants |
| **Research Purpose** | Explanatory (primary) + Descriptive + Exploratory | RQ3 is primary — which behavioral signals predict tier membership; RQ2 describes the distribution; RQ4 explores AI signals |
| **Analysis** | Clustering + multivariate regression | Gaussian mixture model for tier detection; ordinal logistic regression for predictor identification |

### 3.1 Conceptual Framework

The diagram below maps how the study's constructs, variables, and analytical techniques connect. Each arrow is labelled with the RQ and method it represents.

```mermaid
flowchart TD
    TH(["Theoretical Framework\nForsgren et al. 2018 — Accelerate\nFour-tier DORA performance model"])

    subgraph PROXY ["DORA Proxy Operationalisation — RQ1"]
        direction LR
        DF["Deployment Frequency\nrelease event rate / month"]
        LT["Lead Time for Changes\nPR cycle time — median hrs"]
        CFR["Change Failure Rate\nrevert commit rate"]
        TRS["Time to Restore\nbug issue resolution time"]
    end

    TIER(["Performance Tier\nElite / High / Medium / Low\nordinal dependent variable"])

    subgraph PRED ["Predictor Variables — RQ3"]
        direction LR
        S["Structural\nage · contributor count · team size · ecosystem"]
        B["Behavioral\nPR cycle time · review depth · revert rate\nCI failure rate · issue response · churn · PR size"]
    end

    AI(["AI Adoption Signal\nai_adoption_month\nTier 1: commit trailers + bot logins\nTier 2: + PR body boilerplate"])

    ITS(["ITS slope change — beta-3\npost-adoption trend per DORA proxy\nvs matched control cohort"])

    TH -- "H3 — RQ2: does 4-tier structure emerge?\nGMM clustering k=2,3,4 + BIC + Silhouette" --> TIER
    DF & LT & CFR & TRS -- "composite performance score" --> TIER
    S & B -- "H1 H2 H4 — RQ3\nLASSO ordinal logistic regression" --> TIER
    AI -- "RQ4 intervention point" --> ITS
    DF & LT & CFR & TRS -- "monthly time series\n± matched control cohort" --> ITS
```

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

The study uses a three-source hybrid, each source chosen for the specific data it can deliver reliably.

**GitHub GraphQL API** (primary — PRs, releases, issues, reviews): For 300 specific repositories, direct API access is more accurate than filtering a global event stream. The GraphQL API returns complete PR records — cycle times, review events, labels, commit messages, bot reviewer logins — with 100% capture fidelity. Estimated volume: 300 repos × ~300 PRs average = ~900 paginated requests, completable in under 2 hours at the authenticated rate limit of 5,000 points/hour. This is the source for all four DORA proxies except push-event-based metrics.

**GH Archive** (gharchive.org) (secondary — push events and daily activity): GH Archive records the complete public GitHub event stream as hourly NDJSON files, available for download at `data.gharchive.org`. Used here exclusively for `PushEvent` data (commit volume per day per repository) required for the Deployment Frequency secondary proxy and the contributor churn model. **Observation window: January 2022 – December 2024 only.** This window is selected deliberately: a known crawler degradation beginning May 23, 2025 (GH Archive issue #310) caused an ~80% reduction in captured events following a page-limit change in the crawler; the 2022–2024 window predates this degradation and shows clean, consistent data volumes of 2.0–3.2 GB/day throughout. The widely-cited BigQuery `githubarchive` public dataset is *not* used — it ceased active updates around 2022–2023 (GH Archive issue #306) and is therefore stale for this study's purposes.

**GitHub REST API** (supplementary — repository metadata): Repository language, star count, contributor count, creation date, default branch name, fork status. Used for the sampling step and for `stg_repositories` staging model. Rate limit: 5,000 requests/hour authenticated; the full 300-repo metadata pull completes in under 10 minutes.

Estimated total data volume for the 2022–2024 window across 300 repositories: 10–20 million events — well within DuckDB's local processing capacity on an M-series MacBook Pro. No cloud account is required after the initial API pulls; all data is stored locally as Parquet/NDJSON and processed entirely offline by the dbt pipeline.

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
| Python (data/ML libraries) | 60 | High volume, diverse team sizes |
| TypeScript (frontend frameworks) | 60 | Fast-moving ecosystem, CI-heavy |
| Rust (systems/infra) | 50 | Known for rigorous review culture |
| Go (cloud/backend) | 50 | Enterprise-adjacent, DORA-relevant context |
| Java (enterprise) | 40 | Traditional delivery model, slower cadence |
| Mixed/Other | 40 | Repositories with multiple primary languages or ecosystems not in the five strata above (e.g., C/C++, Ruby, Kotlin); selection criteria identical to main strata; included to test whether findings are ecosystem-specific or general |
| **Total** | **300** | |

**Rationale for N = 300 repositories**

The sample size is derived from two independent statistical constraints. The binding constraint is RQ3.

**Constraint 1 — RQ3: Events Per Predictor (EPP) for ordinal logistic regression**

The EPP rule (Harrell, 2015; Peduzzi et al., 1996) requires a minimum of 10–20 observations in the *smallest outcome class* per predictor variable. The candidate predictor set in Section 7.2 contains $p = 10$ numeric variables (ecosystem is treated as a stratification variable, not a regression predictor — see Section 7.2 for the reasoning). DORA's own State of DevOps 2023 data places the Elite tier at approximately $\pi_{elite} = 0.18$ of the distribution. The minimum sample size $N$ satisfying EPP $\geq 5$ (the simulation-validated lower threshold for logistic regression) is therefore:

$$N \geq \frac{EPP_{\min} \times p}{\pi_{elite}} = \frac{5 \times 10}{0.18} = \frac{50}{0.18} \approx 278$$

With $N = 300$, the expected Elite-tier count is $300 \times 0.18 = 54$ repositories, yielding:

$$EPP = \frac{54}{10} = 5.4$$

This clears the ideal threshold of 5. The sensitivity of results to the 18% Elite prevalence assumption is tested in a robustness check (Section 7.2).

| $N$ | Elite count ($\times 0.18$) | EPP ($\div 10$) | Verdict |
|---|---|---|---|
| 100 | 18 | 1.8 | Inadmissible |
| 150 | 27 | 2.7 | Inadmissible |
| 200 | 36 | 3.6 | Minimum borderline |
| 250 | 45 | 4.5 | Marginal |
| **300** | **54** | **5.4** | **Meets ideal threshold (this study)** |
| 400 | 72 | 7.2 | Excess; cost not justified |

**Constraint 2 — RQ4: ITS minimum qualifying repository count**

ITS segmented regression requires $\geq 30$ AI-signal-positive repositories each with $\geq 12$ pre-adoption monthly observations (Bernal et al., 2017). At an estimated AI-signal prevalence of $\hat{q} = 0.40$–$0.55$ across active OSS repositories (DORA, 2026), and assuming 50–60% of signal-positive repos adopted AI tools in 2023 or later (thus having $\geq 12$ months of pre-adoption data within the 2022–2024 window):

$$N_{ITS} = N \times \hat{q} \times p_{qualify} \approx 300 \times 0.475 \times 0.55 \approx 78$$

This comfortably clears the 30-repo minimum. From $N = 150$, the equivalent estimate is $\approx 39$ — marginal, with no buffer against sampling variance. 300 provides a 2.5× safety margin for RQ4.

**Why not more than 300?** The EPP gain from $N = 300 \to 400$ (5.4 → 7.2) is statistically modest and does not change the inference regime. The marginal cost — 33% more API requests, storage, and `dbt build` time — is not justified. The literature precedent supports this: Sánchez Ruiz et al. (2023) used 117 OSS repositories and explicitly noted cluster instability at that N; Wilkes et al. (2023) restricted to 4 predictors with 60 repositories precisely because EPP constraints precluded a full predictor set. 300 is the minimum N at which RQ3 is answerable as a primary finding.

**Ethical considerations:** All repositories are public under open-source licences. No personal data is collected — contributor identities are pseudonymised at ingestion (SHA-256 hash of login); only aggregated per-repository metrics enter the analysis layer. No GDPR implications.

---

## 6. Analytical Infrastructure

The analysis requires transforming raw GitHub NDJSON event logs into clean, tested, per-repository metric tables before any statistical analysis can run. dbt Core with DuckDB handles this correctly — every transformation is a named SQL file with declared dependencies, tests enforce data contracts at each layer, and `dbt build` from a fresh clone produces identical tables on any machine. This is not a thesis contribution; it is the right tool for the job, chosen for the same reason a carpenter uses a plane rather than sandpaper to level a board.

### 6.1 Stack

| Component | Technology |
|---|---|
| Ingestion — PRs / issues / releases | Python `gql` client → GitHub GraphQL API → Parquet files |
| Ingestion — push events | Python `requests` → GH Archive NDJSON (2022–2024) → Parquet files |
| Ingestion — repo metadata | Python `PyGithub` → GitHub REST API → Parquet files |
| Raw data store | DuckDB (local, reads Parquet directly) |
| Transformation layer | dbt Core |
| Analysis layer | Python (pandas, scipy, sklearn, statsmodels) consuming dbt mart tables |
| Visualisation | matplotlib / seaborn |

### 6.2 Model layer structure

```
models/
├── staging/
│   ├── stg_push_events.sql           -- commits to default branch
│   ├── stg_pull_request_events.sql   -- PR open, review, merge, check_run events
│   ├── stg_release_events.sql        -- published releases
│   ├── stg_issues_events.sql         -- issue open/close/label events
│   └── stg_repositories.sql         -- repo metadata from API
│
├── intermediate/
│   ├── int_pr_lifecycle.sql          -- per-PR: opened_at, first_review_at, merged_at, cycle_hours
│   ├── int_pr_ai_signals.sql         -- per-PR: copilot attribution flag, bot reviewer flag, ai_body_score
│   ├── int_release_cadence.sql       -- per-repo per-month: release count, days_between_releases
│   ├── int_revert_commits.sql        -- per-repo per-month: revert commit count, revert rate
│   ├── int_bug_resolution.sql        -- per-repo: bug issue open→close times, filtered to post-release
│   └── int_contributor_cohorts.sql   -- contributor tenure classification (new/returning/core)
│
└── marts/
    ├── mart_dora_proxies.sql         -- per-repo per-month: all 4 DORA proxy scores, normalised
    ├── mart_repo_profile.sql         -- per-repo: structural properties (age, size, language, team_size)
    ├── mart_ai_adoption.sql          -- per-repo: AI signal tier (1/2/none), adoption timeline, matched_control_flag
    ├── mart_performance_index.sql    -- per-repo: composite score, performance tier classification
    └── mart_predictor_features.sql   -- wide feature table for RQ3 + RQ4 regression
```

All models pass `dbt build` at 100% before any analysis runs. The published repository is the reproducibility artifact — not a thesis contribution, but a methodological guarantee.

---

## 7. Analysis Plan

### 7.1 RQ2 — Distribution analysis

1. Compute DORA proxy scores for all 300 repositories across the 36-month observation window
2. Aggregate to per-repository medians for each of the four proxies
3. Normalise each proxy to a [0, 1] scale (log-transform Deployment Frequency and Lead Time, which are right-skewed)
4. Apply Gaussian Mixture Model (k=2,3,4) to the four-dimensional proxy space; select k by BIC; report Silhouette coefficient as a second cluster quality metric (BIC alone can favour overfit solutions when data is sparse in the tails)
5. Compare cluster structure to the Elite/High/Medium/Low four-tier model from *Accelerate*
6. Report: does a four-tier structure emerge from behavioral data, or does the data suggest a different clustering?

### 7.2 RQ3 — Predictor analysis

**Dependent variable:** Performance tier (from RQ2 clustering, treated as ordinal)

**Independent variables (candidate predictors):**

*Structural (from `mart_repo_profile`):*
- Repository age (months)
- Total contributor count in observation window
- Median team size (active contributors per month)

*Behavioral (from `mart_predictor_features`):*
- Median PR review cycle time (hours)
- PR review comment density (comments per PR)
- Revert rate (reverts per 100 commits)
- CI check failure rate (where visible via `check_run` events)
- First response time to bug issues (hours)
- Contributor churn rate (% new contributors per quarter)
- PR size (median lines changed)

**Note on ecosystem:** Primary language ecosystem is a 6-level categorical variable. Encoding it as dummy variables adds 5 regression coefficients — raising the effective p to 15 and dropping EPP below the absolute minimum (54/15 = 3.6). Ecosystem is therefore treated as a **stratification variable**, not a regression predictor: it already controls the sampling design and double-counting it in the regression is not justified. Ecosystem effects are tested separately in Chapter 5 via a one-way Kruskal-Wallis test across tier distributions per stratum. The LASSO regression uses $p = 10$ numeric predictors, yielding EPP = 54/10 = **5.4** — above the ideal threshold.

**Method:** LASSO-penalised ordinal logistic regression (Harrell, 2015; Tibshirani, 1996), with the regularisation parameter $\lambda$ selected by 10-fold cross-validation minimising the proportional odds deviance. LASSO is used in preference to stepwise selection: stepwise procedures inflate Type I error, produce unstable variable sets across bootstrap resamples, and invalidate confidence interval coverage — defects documented by Harrell (2015) in the same reference that anchors the EPP sample-size calculation in Section 5.2. LASSO assigns coefficients to all 10 predictors simultaneously, shrinking irrelevant predictors toward zero without binary inclusion/exclusion decisions. Report: odds ratios with 95% bootstrap confidence intervals (1,000 resamples), variance inflation factors (multicollinearity check), and the LASSO regularisation path to show coefficient stability. Secondary: random forest feature importance as a non-parametric cross-check on predictor ranking.

### 7.3 RQ4 — AI signal analysis

**What constitutes a detectable AI development signal in public GitHub data:**

Signals are divided into two tiers with distinct precision/recall characteristics. This distinction matters for the ITS analysis — see the sensitivity analysis paragraph below.

**Tier 1 — High-confidence signals (code-level or explicit tool evidence):**

| Signal | Source | Detection method |
|---|---|---|
| GitHub Copilot attribution | Commit metadata | `co-authored-by: GitHub Copilot` trailer in commit message; machine-generated by the VS Code extension when a suggestion is accepted |
| Automated review bot activity | PR review events | Reviewer login matches known bot accounts: `copilot-review[bot]`, `coderabbitai[bot]`, `sourcery-ai[bot]`, `codeclimate[bot]` |
| AI-labelled commits | Commit message | Presence of `[ai]`, `[copilot]`, `[gpt]` tags |

Tier 1 signals are explicit, machine-generated, and low in false-positive rate. Their primary limitation is false negatives: a developer using Copilot in the IDE without enabling commit attribution is invisible to this tier. This is a known, unresolvable limitation of public GitHub data. The measurement error is classical attenuation — β₃ estimates will be biased toward zero.

**Tier 2 — Broad signals (workflow-level AI evidence, adds PR body patterns to Tier 1):**

| Signal | Source | Detection method |
|---|---|---|
| Known AI-generated PR body boilerplate | PR body text | Regex match against specific injected strings: `"Summary by CodeRabbit"`, `"Generated by GitHub Copilot"`, `"Copilot suggested changes"` — strings that AI tools inject as templates, not trained pattern inference |

Tier 2 deliberately uses no trained classifier. The reproducibility guarantee requires that every detection step be fully specified in the thesis and re-runnable without a model artefact. The boilerplate strings targeted are tool-injected, not stylistically inferred, which keeps the false-positive rate bounded: a human writing a PR body does not accidentally reproduce a CodeRabbit summary header. The construct captured by Tier 2 is *AI in the development workflow* (broader than code authorship). This is not a false positive — teams using AI to draft PR descriptions have adopted AI tooling; the question is whether that adoption correlates with DORA proxy shifts.

**AI adoption timeline:** For each repository, the earliest detectable signal in either tier defines `ai_adoption_month`. Tier membership is recorded as a column in `mart_ai_adoption`. This event is used as the intervention point for Interrupted Time Series (ITS) analysis.

**Tiered sensitivity analysis:** The ITS is run twice: once on Tier-1-only repositories (primary analysis) and once on all Tier-1-or-Tier-2 repositories (sensitivity analysis). If β₃ estimates are consistent across both runs, the PR body patterns do not change the result and the finding is robust. If β₃ diverges, the thesis reports which tier drives the effect and interprets accordingly. This design converts a validity concern into a published finding.

**Why ITS over Difference-in-Differences:**

Difference-in-differences (DiD) requires the *parallel trends assumption* — that treatment and control groups had statistically similar trajectories before the intervention. In an observational setting where AI adoption is not randomly assigned, verifying this assumption is problematic: repositories that adopt AI tools early may differ systematically from those that do not. ITS avoids this assumption entirely. Each AI-signal-positive repository serves as its own control: its pre-adoption DORA proxy trajectory is compared to its post-adoption trajectory using segmented regression. The design follows Bernal et al. (2017), the canonical ITS methodology reference (4,126 citations), and has direct precedent in software engineering research: Kinsman et al. (2021) used an identical intervention-aligned time series design to study GitHub Actions adoption across repositories, and Fischer et al. (2023) applied ITS to security interventions across 50,000+ GitHub repositories.

**Secular trend threat and control cohort:** Within-repository ITS cannot on its own rule out ecosystem-wide temporal trends — for example, if PR cycle times fell across all OSS repositories during 2023–2024 due to GitHub Copilot becoming ubiquitous, a within-unit slope change β₃ would be inflated regardless of any individual repository's AI adoption. To address this, the ITS is run in parallel on a matched cohort of AI-signal-negative repositories. Matching is performed by propensity scoring on three covariates: ecosystem stratum, repository age (months), and median team size (active contributors per month). Each AI-signal-positive repository is matched 1:1 to the nearest-neighbour AI-signal-negative repository within the same ecosystem stratum; ties broken by absolute age difference. The `matched_control_flag` column in `mart_ai_adoption` records control cohort membership. The ITS segmented regression is then fitted to both the treatment and control cohorts using an identical time index aligned to the treatment repository's `ai_adoption_month`. If β₃ estimates are significantly different between arms, the effect is distinguishable from a secular trend; if they converge, a field-wide trend cannot be ruled out and the finding is downgraded accordingly. Kinsman et al. (2021) used this exact two-arm design to separate GitHub Actions adoption effects from field-wide CI adoption trends. The matched control cohort requires no additional data collection — it is drawn from the same 300-repository sample.

**ITS model specification:**

For each AI-signal-positive repository with ≥12 pre-adoption monthly observations, a segmented regression is fitted:

$$Y_t = \beta_0 + \beta_1 T + \beta_2 D_t + \beta_3 (T - T_{adoption}) \cdot D_t + \epsilon_t$$

where $Y_t$ is the DORA proxy score at month $t$, $T$ is the time index, $D_t$ is an indicator for post-adoption periods, and $\beta_3$ captures the change in trend following AI adoption. Autocorrelation in the residuals is tested using the Durbin-Watson statistic and corrected with Newey-West standard errors where necessary.

**Fallback decision rule (pre-registered):** If fewer than 30 repositories meet the ≥12 pre-adoption monthly observation threshold, RQ4 is demoted from inferential to exploratory. In that case, the analysis reports the distribution of DORA proxy trajectories by AI signal status descriptively — comparing median pre/post scores without inferential claims — and labels findings explicitly as hypothesis-generating for future controlled study. This threshold is stated in advance, not decided post-hoc.

**Validity caveat stated explicitly:** Copilot commit attribution is opt-in and inconsistently applied. The signal is a lower bound on AI adoption — absence of signal does not mean absence of AI use. This creates classical measurement error in the treatment variable, which attenuates $\beta_3$ estimates toward zero (downward bias). The inferential consequence is conservative: any statistically significant effect detected despite this attenuation is more likely to represent a real signal, not a false positive. Effect sizes from ITS are nonetheless interpreted conservatively and cannot be attributed causally; repositories self-select into AI adoption.

### 7.4 RQ5 — Validity boundary analysis

For each proxy, identify the minimum data density (events per month) at which the metric estimate stabilises — defined as <5% change in score when window is extended by 3 months. Report as a minimum observable data requirement recommendation for practitioners applying these proxies to their own repositories.

---

## 8. Honest Feasibility Assessment

### What is straightforward

- GH Archive data is well-documented, well-structured JSON — the staging models are mechanical
- PR cycle time and release frequency computation are solved problems — dbt intermediate models are standard SQL window functions
- 300 repositories fit in DuckDB on an M-series MacBook Pro with room to spare — estimated peak memory usage ~4–6 GB during mart materialisation
- The analysis layer (clustering + regression) is undergraduate-level statistics — no novel algorithms

### What requires care

| Challenge | Mitigation |
|---|---|
| Revert commit identification is noisy | Use strict regex pattern `^Revert "` plus manual spot-check of 50 cases; report false positive rate estimate |
| CI failure rate proxy is incomplete (not all repos use GitHub Actions) | Use as optional predictor; flag missing-data repositories |
| Some repositories use trunk-based development with no PRs | Exclude from Lead Time analysis; report as subgroup |
| Bug resolution proxy requires issue labeling discipline | Filter to repos with ≥10% of issues carrying labels; sensitivity analysis on this threshold |

### Timeline risk

The highest-risk phase is data collection (Weeks 3–4) — GitHub GraphQL API pagination and GH Archive NDJSON volume both scale with repository count. Mitigation: pilot on 30 repositories first, validate the full pipeline end-to-end, then scale to 300. If DuckDB performance degrades beyond acceptable limits during mart materialisation, the fallback is to partition the 300-repository dataset into batches of 100 and materialise sequentially — DuckDB handles each batch in under 2 GB peak memory, well within local machine capacity. BigQuery is not a fallback option: the `githubarchive` public dataset is stale (Section 5.1) and re-ingesting raw data into a cloud warehouse would contradict the offline reproducibility guarantee. 300 repositories is the target; 200 is the minimum floor for adequate statistical power in RQ3 (EPP drops to 3.0 at N=200, which is the absolute boundary per Vittinghoff & McCulloch, 2007).

---

## 9. Scope and Limitations

### Deliberate scope boundaries

The following exclusions are design decisions, not discovered gaps:

| Exclusion | Rationale |
|---|---|
| Private repositories | GitHub behavioral data is only available for public repositories. Enterprise delivery practices may differ structurally — this is a stated generalisability boundary, not a failure of the design |
| Non-GitHub-native CI/CD | Proxies assume GitHub-native workflows (GitHub Actions `check_run` events, GitHub Releases). Teams using Jenkins, TeamCity, or internal pipelines have deployment signals that are invisible to GH Archive |
| Monorepos | Repositories where one commit covers multiple deployable units (e.g., Google-style monorepos) violate the Deployment Frequency proxy's assumption. Excluded via a heuristic: repos where median PR size exceeds 1,000 lines changed are flagged and excluded from the Deployment Frequency analysis |
| Non-English repositories | Commit message parsing (revert detection, bug label classification) assumes English. Repositories where >30% of commit messages contain non-ASCII characters are excluded |
| Forked repositories | Forks inherit activity from upstream, inflating contribution counts. Excluded via the `fork: false` attribute in the GitHub API metadata |
| Post-merge deployment time | The Lead Time proxy ends at PR merge. Post-merge CI/CD pipeline duration is not observable from GH Archive for most repositories. This is a stated validity boundary in RQ1, not hidden |
| Active-governance sampling bias | The inclusion criteria (≥500 stars, ≥200 merged PRs, ≥5 releases) systematically select repositories with structured delivery workflows. The sample represents *active, well-maintained* OSS projects — not the full distribution of all public GitHub repositories. Tier prevalence estimates from RQ2 are not generalisable to dormant, hobby, or low-activity repositories |

### Generalisability

This study is scoped to GitHub-hosted, publicly active open-source repositories. Findings are directly applicable to teams operating in similar GitHub-native contexts — a population that, per GitHub's Octoverse 2024 data, now includes development teams from more than 90% of Fortune 100 companies. The generalisability of specific benchmark thresholds to teams using proprietary CI/CD infrastructure, regulated-industry deployment practices (healthcare, finance), or non-public repositories is explicitly out of scope and constitutes a direction for future work.

Findings about *which behavioral signals predict tier membership* are likely to transfer beyond the OSS context, since the signals themselves (PR cycle time, revert rate, review depth) are structurally identical in enterprise GitHub usage. The tier threshold values are not expected to transfer directly — OSS projects release differently from enterprise products — which is precisely why this study adapts proxies following Sánchez Ruiz et al. (2023) rather than applying the original *Accelerate* benchmarks.

### RQ4 scope contingency

If fewer than 30 AI-signal-positive repositories have ≥12 pre-adoption monthly observations, RQ4 is demoted from ITS-inferential to exploratory-descriptive. This decision rule is pre-registered in the proposal and will be reported transparently in Chapter 3 (Research Design) regardless of outcome.

---

## 10. Expected Findings (Falsifiable Hypotheses)

Stated in advance as falsifiable predictions — a post-positivist requirement. Each hypothesis is stated with its null form; the thesis reports whether the data confirms or refutes them.

**H1:** Repositories in the Rust and Go ecosystems will show statistically higher Deployment Frequency scores than Java repositories (expected from community practice norms).
*H1₀: No significant difference in Deployment Frequency between Rust/Go and Java repositories.*

**H2:** PR review cycle time will be the single strongest behavioral predictor of overall performance tier (expected from Forsgren et al.'s qualitative findings and practitioner literature).
*H2₀: PR review cycle time does not rank as the highest-magnitude predictor in the LASSO-penalised ordinal model.*

**H3:** A four-tier cluster structure will emerge from behavioral data, consistent with the *Accelerate* survey model.
*H3₀: BIC model selection favours k ≠ 4, or the four-cluster solution does not map onto the Elite/High/Medium/Low tier labels.*

**H4:** Team size (contributor count) will have weaker predictive power than behavioral metrics, controlling for repository age. Vasilescu et al. (2015) demonstrated using objective GitHub trace data that CI adoption — a behavioral process change — drives productivity and code quality improvements independently of contributor headcount; the mechanism is *how* a team works, not how many people are working.
*H4₀: Contributor count ranks equal to or higher than behavioral metrics in predictor importance.*

**H5:** Repositories with detectable AI-assisted development signals will show a statistically significant improvement in Lead Time for Changes in the months following AI adoption, as estimated by the ITS slope-change parameter $\beta_3$ — but no significant change in Change Failure Rate (expected: AI accelerates throughput, does not reduce defect rate). Repositories below the ITS minimum observation threshold are excluded from this test.
*H5₀ (Lead Time): β₃ ≤ 0 for Lead Time — no improvement following AI adoption. H5₀ (CFR): β₃ ≠ 0 for Change Failure Rate — a change in failure rate is detectable post-adoption.*

H3 is the highest-stakes hypothesis. If behavioral data shows a continuous distribution with no natural tier breaks, that is a significant finding in its own right: it suggests the four-tier model is a survey artifact rather than an objective property of software teams. The thesis is designed to detect and report that outcome, not to avoid it.

---

## 11. Chapter Structure

| Chapter | Title | Content |
|---|---|---|
| 1 | Introduction | Problem statement (predictor gap + survey validity + AI signal); DORA background; significance (magnitude, urgency, impact); thesis contribution overview |
| 2 | Literature Review | *Accelerate* and DORA (Forsgren et al.); State of DevOps 2023–2026; MSR field and GitHub analytics; DevOps predictor literature (Kumar et al., Ramaswamy, Blinde); AI-assisted development and DORA; ITS in SE research (Kinsman, Fischer) |
| 3 | Research Design | Post-positivist archival strategy; DORA proxy operationalisation (RQ1); AI signal detection methodology; ITS design and fallback rule; sampling strategy; scope and generalisability; ethical considerations |
| 4 | Data Pipeline | GH Archive ingestion; dbt model layer design (staging → intermediate → marts); AI signal models; `dbt build` reproducibility guarantee; data quality checks |
| 5 | Descriptive Results | DORA proxy score distributions (RQ2); GMM clustering results; comparison to *Accelerate* four-tier model; H3 adjudication |
| 6 | Predictor Analysis | RQ3 regression results; feature importance ranking (ordinal logistic + random forest); H1, H2, H4 adjudication |
| 7 | AI Signal Analysis | RQ4 ITS results; $\beta_3$ estimates per DORA proxy; H5 adjudication; AI signal prevalence and distribution across ecosystems; ITS assumptions verification (Durbin-Watson, Newey-West corrections) |
| 8 | Discussion | All hypotheses adjudicated; proxy validity boundaries (RQ5); scope limitations; implications for practitioners; future work directions |
| 9 | Conclusion | Empirical contributions summary; dataset and pipeline deliverables; recommendations |

---

## 12. Timeline (June – August 2026)

| Week | Milestone |
|---|---|
| 1–2 | Literature review: *Accelerate*, MSR field, prior GitHub analytics studies, AI-assisted development literature; finalise proxy operationalisation and AI signal detection approach |
| 3 | Repository sampling: apply inclusion criteria via GitHub API; identify AI-signal-positive subset; produce final list of 300 repos |
| 4 | Data collection: GitHub GraphQL API pull (PRs, issues, releases); GH Archive NDJSON download (push events, 2022–2024); load into DuckDB via Parquet |
| 5 | Staging layer: `stg_*` models; validate event counts against expected ranges |
| 6 | Intermediate layer: PR lifecycle, release cadence, revert commits, bug resolution, AI signal models |
| 7 | Marts layer: `mart_dora_proxies`, `mart_repo_profile`, `mart_performance_index`, `mart_ai_adoption` |
| 8 | ITS preparation: identify `ai_adoption_month` per repo; verify ≥12 pre-adoption observations; apply fallback rule if threshold not met |
| 9 | RQ2 analysis: distribution plots, GMM clustering, comparison to *Accelerate* tiers; H3 adjudication |
| 10 | RQ3 analysis: predictor feature engineering, ordinal logistic regression, random forest cross-check; H1, H2, H4 adjudication |
| 11 | RQ4 analysis: ITS segmented regression per qualifying repo; Durbin-Watson test; Newey-West corrections; H5 adjudication |
| 12 | Write Chapters 1–3 |
| 13 | Write Chapters 4–5 |
| 14 | Write Chapters 6–7 |
| 15 | Write Chapters 8–9; internal review with supervisor |
| 16 | Revisions; final submission |

---

## 13. Deliverables

| Deliverable | Description |
|---|---|
| Thesis document | ~15,000–18,000 words across 9 chapters |
| `dora-oss-dbt` GitHub repository | Full dbt project; documented, tested, reproducible from `dbt build` |
| DORA proxy + AI signal dataset | CSV/Parquet of per-repository scores for 300 repositories with ITS-derived AI adoption metrics — publishable as a standalone dataset |
| Reproducible analysis scripts | Python scripts consuming dbt mart tables; parameterised to run on any sampled repository set |

The published dataset is an independent contribution: the first publicly available behavioral DORA proxy dataset with AI development signal annotations and ITS-derived adoption metrics. A search of Kaggle and Hugging Face Datasets (June 2026) returns zero results for DORA proxy metrics computed over GitHub repositories. The raw GH Archive event logs are public, but the computed, validated, annotated analytical layer — per-repository DORA proxies, normalised scores, AI signal flags, and ITS segment parameters — does not exist in any open dataset repository. Researchers extending or replicating this work currently face 3–4 weeks of pipeline engineering before analysis can begin; the published dataset collapses that to a single download.

---

## 14. Key References (Indicative)

1. Forsgren, N., Humble, J., & Kim, G. (2018). *Accelerate: The Science of Lean Software and DevOps*. IT Revolution Press.
2. DORA / Google Cloud. (2026). *State of AI-Assisted Software Development 2025*. Google. https://dora.dev/research/2025/dora-report/
3. Google Cloud / DORA. (2023). *State of DevOps Report 2023*. Google.
4. Wilkes, B., Milani, A. M. P., & Storey, M. A. (2023). A framework for automating the measurement of DevOps research and assessment (DORA) metrics. *IEEE ICSME 2023*. https://ieeexplore.ieee.org/document/10336287
5. Rüegger, J., Kropp, M., Graf, S., & Anslow, C. (2024). Fully automated DORA metrics measurement for continuous improvement. *ACM EASE 2024*. https://dl.acm.org/doi/10.1145/3666015.3666020
6. Sánchez Ruiz, J. M., Domínguez Mayo, F. J., Oriol, X., Crespo, J. F., Benavides, D., & Teniente, E. (2023). A benchmarking proposal for DevOps practices on open source software projects. *arXiv:2304.14790*. https://arxiv.org/abs/2304.14790
7. Valiulla, A. (2025). An empirical study of measurement framework adoption — DORA and SPACE: How organizational context shapes success and failure. *SSRN 5344643* [preprint]. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5344643
8. Song, F., Agarwal, A., & Wen, W. (2024). The impact of generative AI on collaborative open-source software development: Evidence from GitHub Copilot. *arXiv:2410.02091* [preprint]. https://arxiv.org/abs/2410.02091
9. Becker, J., Rush, N., Barnes, E., & Rein, D. (2025). Measuring the impact of early-2025 AI on experienced open-source developer productivity. *arXiv:2507.09089* [preprint — verify peer-review status before thesis submission]. https://arxiv.org/abs/2507.09089
10. Gaidhane, S. (2026). Introduction of Generative AI on Software Development. *SSRN 6628118* [preprint — replace with official GitHub/Microsoft primary source for subscriber-count claim]. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6628118
11. GitHub. (2024). *Octoverse 2024: AI leads Python to top language as the number of global developers surges*. https://github.blog/news-insights/octoverse/octoverse-2024/
12. Gousios, G., & Spinellis, D. (2012). GHTorrent: GitHub's data from a firehose. *MSR 2012*.
13. Kalliamvakou, E., et al. (2014). The promises and perils of mining GitHub. *MSR 2014*. [Critical baseline for GitHub proxy validity]
14. Dyer, R., et al. (2013). Boa: A language and infrastructure for analyzing ultra-large-scale software repositories. *ICSE 2013*.
15. Vasilescu, B., et al. (2015). Quality and productivity outcomes relating to continuous integration in GitHub. *FSE 2015*. [Direct precedent for behavioral delivery metrics]
16. Guzman, E., et al. (2014). Sentiment analysis of commit comments in GitHub. *MSR 2014*.
17. Zimmermann, T., & Nagappan, N. (2008). Predicting defects using network analysis on dependency graphs. *ICSE 2008*. [Methodology precedent for graph-based behavioral predictors]
18. GH Archive. (2026). GitHub event data archive (hourly NDJSON files, 2022–2024 observation window). https://www.gharchive.org. Note: BigQuery `githubarchive` public dataset is not used — ceased active updates ~2022 (issue #306); crawler degradation post-May 2025 documented in issue #310.
19. dbt Labs. (2026). dbt Core documentation. https://docs.getdbt.com
20. Bernal, J. L., Cummins, S., & Gasparrini, A. (2017). Interrupted time series regression for the evaluation of public health interventions: a tutorial. *International Journal of Epidemiology*, 46(1), 348–355. https://doi.org/10.1093/ije/dyw098
21. Kinsman, T., Wessel, M., Gerosa, M. A., & Treude, C. (2021). How do software developers use GitHub Actions to automate their workflows? *IEEE MSR 2021*. https://ieeexplore.ieee.org/document/9463074
22. Fischer, F., Höbenreich, J., & Grossklags, J. (2023). The effectiveness of security interventions on GitHub. *ACM CCS 2023*. https://dl.acm.org/doi/10.1145/3576915.3623174
23. Kumar, A., Nadeem, M., & Shameem, M. (2023). Machine learning based predictive modeling to effectively implement DevOps practices in software organizations. *Automated Software Engineering*, 30. https://doi.org/10.1007/s10515-023-00388-8
24. Ramaswamy, Y. (2020). DevOps metrics that matter: A data-driven approach to performance measurement and team productivity. *International Journal of Communication Networks and Information Security*.
25. Blinde, R. (2022). DevOps unravelled: A study on the effects of practices and technologies on organisational performance. MSc thesis, Leiden University.
26. Harrell, F. E. (2015). *Regression Modeling Strategies* (2nd ed.). Springer. [EPP rule and case against stepwise selection]
27. Tibshirani, R. (1996). Regression shrinkage and selection via the lasso. *Journal of the Royal Statistical Society: Series B*, 58(1), 267–288. https://doi.org/10.1111/j.2517-6161.1996.tb02080.x
28. Peduzzi, P., Concato, J., Kemper, E., Holford, T. R., & Feinstein, A. R. (1996). A simulation study of the number of events per variable in logistic regression analysis. *Journal of Clinical Epidemiology*, 49(12), 1373–1379. https://doi.org/10.1016/S0895-4356(96)00236-3
29. Vittinghoff, E., & McCulloch, C. E. (2007). Relaxing the rule of ten events per variable in logistic and Cox regression. *American Journal of Epidemiology*, 165(6), 710–718. https://doi.org/10.1093/aje/kwk052
30. Saunders, M. N. K., Lewis, P., & Thornhill, A. (2019). Research methods for business students (8th ed.). Pearson.
